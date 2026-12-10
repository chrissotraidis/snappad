#!/usr/bin/env python3
"""Verify retry, resume, checksum, and cache handling for MIPS binutils downloads."""

from __future__ import annotations

import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/build-mips-binutils.sh"
PAYLOAD = b"snappad-binutils-test-payload-" * 2048
PAYLOAD_SHA512 = hashlib.sha512(PAYLOAD).hexdigest()


class ScriptedDownloadServer:
    def __init__(self, handler_fn):
        self.requests: list[dict[str, str | None]] = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                entry = {
                    "path": self.path,
                    "range": self.headers.get("Range"),
                }
                outer.requests.append(entry)
                handler_fn(self, len(outer.requests), entry)

            def log_message(self, format: str, *args) -> None:
                return

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}/binutils.tar.xz"

    def __enter__(self) -> "ScriptedDownloadServer":
        self.thread.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)


def run_download(
    url: str,
    archive: Path,
    expected_sha512: str,
    attempts: int = 4,
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["SNAPPAD_BINUTILS_DOWNLOAD_ATTEMPTS"] = str(attempts)
    env["SNAPPAD_BINUTILS_RETRY_DELAY"] = "0"
    command = (
        f'source "{SCRIPT}" && '
        'download_verified_binutils_archive "$1" "$2" "$3"'
    )
    return subprocess.run(
        ["bash", "-c", command, "binutils-test", url, str(archive), expected_sha512],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


class BuildMipsBinutilsDownloadTests(unittest.TestCase):
    def test_reuses_verified_cached_archive_without_network(self) -> None:
        def fail_if_called(handler, call_num, entry):
            handler.send_response(500)
            handler.end_headers()

        with tempfile.TemporaryDirectory() as tmpdir, ScriptedDownloadServer(fail_if_called) as srv:
            archive = Path(tmpdir) / "downloads" / "binutils.tar.xz"
            archive.parent.mkdir(parents=True)
            archive.write_bytes(PAYLOAD)

            result = run_download(srv.url, archive, PAYLOAD_SHA512)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(srv.requests, [])
            self.assertEqual(archive.read_bytes(), PAYLOAD)

    def test_resumes_interrupted_partial_transfer(self) -> None:
        split_at = len(PAYLOAD) // 2

        def handler_fn(handler, call_num, entry):
            if call_num == 1:
                handler.send_response(200)
                handler.send_header("Content-Length", str(len(PAYLOAD)))
                handler.end_headers()
                handler.wfile.write(PAYLOAD[:split_at])
                handler.wfile.flush()
                handler.close_connection = True
                return

            range_header = entry["range"]
            self.assertEqual(range_header, f"bytes={split_at}-")
            rest = PAYLOAD[split_at:]
            handler.send_response(206)
            handler.send_header("Content-Range", f"bytes {split_at}-{len(PAYLOAD) - 1}/{len(PAYLOAD)}")
            handler.send_header("Content-Length", str(len(rest)))
            handler.end_headers()
            handler.wfile.write(rest)

        with tempfile.TemporaryDirectory() as tmpdir, ScriptedDownloadServer(handler_fn) as srv:
            archive = Path(tmpdir) / "downloads" / "binutils.tar.xz"
            result = run_download(srv.url, archive, PAYLOAD_SHA512, attempts=3)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(srv.requests), 2)
            self.assertEqual(archive.read_bytes(), PAYLOAD)
            self.assertEqual(list(archive.parent.glob("*.part.*")), [])

    def test_recovers_from_failed_resume_with_clean_retry(self) -> None:
        split_at = len(PAYLOAD) // 3

        def handler_fn(handler, call_num, entry):
            if call_num == 1:
                handler.send_response(200)
                handler.send_header("Content-Length", str(len(PAYLOAD)))
                handler.end_headers()
                handler.wfile.write(PAYLOAD[:split_at])
                handler.wfile.flush()
                handler.close_connection = True
            elif call_num == 2:
                self.assertEqual(entry["range"], f"bytes={split_at}-")
                handler.send_response(416)
                handler.end_headers()
            else:
                self.assertIsNone(entry["range"])
                handler.send_response(200)
                handler.send_header("Content-Length", str(len(PAYLOAD)))
                handler.end_headers()
                handler.wfile.write(PAYLOAD)

        with tempfile.TemporaryDirectory() as tmpdir, ScriptedDownloadServer(handler_fn) as srv:
            archive = Path(tmpdir) / "downloads" / "binutils.tar.xz"
            result = run_download(srv.url, archive, PAYLOAD_SHA512, attempts=4)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(srv.requests), 3)
            self.assertEqual(archive.read_bytes(), PAYLOAD)
            self.assertEqual(list(archive.parent.glob("*.part.*")), [])

    def test_retries_after_checksum_mismatch_and_repairs_stale_archive(self) -> None:
        def handler_fn(handler, call_num, entry):
            body = b"corrupt-bytes" if call_num == 1 else PAYLOAD
            handler.send_response(200)
            handler.send_header("Content-Length", str(len(body)))
            handler.end_headers()
            handler.wfile.write(body)

        with tempfile.TemporaryDirectory() as tmpdir, ScriptedDownloadServer(handler_fn) as srv:
            archive = Path(tmpdir) / "downloads" / "binutils.tar.xz"
            archive.parent.mkdir(parents=True)
            archive.write_bytes(b"stale-partial-archive")

            result = run_download(srv.url, archive, PAYLOAD_SHA512, attempts=3)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(srv.requests), 2)
            self.assertEqual(archive.read_bytes(), PAYLOAD)
            self.assertEqual(list(archive.parent.glob("*.part.*")), [])

    def test_exhausted_retries_leave_no_partial_or_corrupt_archive(self) -> None:
        def handler_fn(handler, call_num, entry):
            body = b"wrong-payload"
            handler.send_response(200)
            handler.send_header("Content-Length", str(len(body)))
            handler.end_headers()
            handler.wfile.write(body)

        with tempfile.TemporaryDirectory() as tmpdir, ScriptedDownloadServer(handler_fn) as srv:
            archive = Path(tmpdir) / "downloads" / "binutils.tar.xz"
            result = run_download(srv.url, archive, PAYLOAD_SHA512, attempts=2)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("checksum mismatch", result.stderr)
            self.assertEqual(len(srv.requests), 2)
            self.assertFalse(archive.exists())
            self.assertEqual(list(archive.parent.glob("*.part.*")), [])


if __name__ == "__main__":
    unittest.main()
