#!/usr/bin/env bash
# Build the pinned local MIPS binutils used to inspect and rebuild Pokemon Snap.
set -euo pipefail
script_dir=$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
source "$script_dir/lib/common.sh"

archive_matches_sha512() {
    local file=$1
    local expected=$2
    [[ -f "$file" ]] || return 1
    local actual
    actual=$(shasum -a 512 "$file" | awk '{ print $1 }')
    [[ "$actual" == "$expected" ]]
}

download_verified_binutils_archive() {
    local url=$1
    local archive=$2
    local expected=$3
    local max_attempts=${SNAPPAD_BINUTILS_DOWNLOAD_ATTEMPTS:-4}
    local retry_delay=${SNAPPAD_BINUTILS_RETRY_DELAY:-2}

    [[ "$max_attempts" =~ ^[1-9][0-9]*$ ]] || \
        die "SNAPPAD_BINUTILS_DOWNLOAD_ATTEMPTS must be a positive integer"
    [[ "$retry_delay" =~ ^[0-9]+$ ]] || \
        die "SNAPPAD_BINUTILS_RETRY_DELAY must be a non-negative integer"

    if archive_matches_sha512 "$archive" "$expected"; then
        note "Using verified GNU binutils archive: $archive"
        return 0
    fi

    mkdir -p "$(dirname -- "$archive")"
    local partial="$archive.part.$$"
    binutils_partial_file="$partial"
    trap 'rm -f "${binutils_partial_file:-}"' EXIT INT TERM
    rm -f "$partial"

    local attempt=1
    local last_error="GNU binutils download failed"
    local resumed=0
    while (( attempt <= max_attempts )); do
        local curl_args=(-L --fail --connect-timeout 30 --speed-time 30 --speed-limit 1024 -o "$partial")
        resumed=0
        if [[ -s "$partial" ]]; then
            curl_args+=(-C -)
            resumed=1
        fi

        local rc=0
        curl "${curl_args[@]}" "$url" || rc=$?
        if (( rc == 0 )); then
            if archive_matches_sha512 "$partial" "$expected"; then
                mv -f "$partial" "$archive"
                binutils_partial_file=""
                trap - EXIT INT TERM
                return 0
            fi
            last_error="GNU binutils checksum mismatch"
            rm -f "$partial"
        else
            last_error="GNU binutils download failed (curl exit $rc)"
            # Keep the partial file once for interrupted-transfer resume (18, 28, 56);
            # discard it on any other error or if a resume attempt itself failed.
            if (( resumed == 1 )) || ! [[ "$rc" == 18 || "$rc" == 28 || "$rc" == 56 ]]; then
                rm -f "$partial"
            fi
        fi

        if (( attempt < max_attempts )); then
            note "GNU binutils transfer incomplete (attempt $attempt/$max_attempts: $last_error); retrying..."
            if (( retry_delay > 0 )); then
                sleep "$retry_delay"
            fi
        fi
        (( attempt += 1 ))
    done

    rm -f "$partial"
    binutils_partial_file=""
    trap - EXIT INT TERM
    die "$last_error after $max_attempts attempts"
}

main() {
    for command in curl jq make shasum tar; do
        require_command "$command"
    done

    local version tools_root prefix archive source_dir build_dir url expected build_jobs
    version=$(jq -er '.decomp.toolchain.mipsBinutils.version' "$SNAPPAD_LOCK")
    tools_root="$SNAPPAD_ROOT/build-tools"
    prefix="$tools_root/mips-binutils-$version"
    archive="$tools_root/downloads/binutils-$version.tar.xz"
    source_dir="$tools_root/binutils-$version"
    build_dir="$tools_root/mips-binutils-$version-build"

    if [[ -x "$prefix/bin/mips-linux-gnu-readelf" && \
          -x "$prefix/bin/mips-linux-gnu-as" ]]; then
        note "Local MIPS binutils already ready: $prefix"
        exit 0
    fi

    mkdir -p "$tools_root/downloads" "$build_dir"
    url=$(jq -er '.decomp.toolchain.mipsBinutils.url' "$SNAPPAD_LOCK")
    expected=$(jq -er '.decomp.toolchain.mipsBinutils.sha512' "$SNAPPAD_LOCK")
    download_verified_binutils_archive "$url" "$archive" "$expected"

    if [[ ! -x "$source_dir/configure" ]]; then
        rm -rf "$source_dir"
        tar -xf "$archive" -C "$tools_root"
    fi
    if [[ ! -f "$build_dir/Makefile" ]]; then
        (
            cd "$build_dir"
            "$source_dir/configure" \
                --prefix="$prefix" --target=mips-linux-gnu \
                --disable-gdb --disable-gprof --disable-nls --disable-werror \
                --without-zstd --without-debuginfod
        )
    fi

    build_jobs=$(configured_build_jobs)
    make -C "$build_dir" ${build_jobs:+-j"$build_jobs"}
    make -C "$build_dir" install
    [[ -x "$prefix/bin/mips-linux-gnu-readelf" ]] || \
        die "local MIPS readelf was not produced"
    [[ -x "$prefix/bin/mips-linux-gnu-as" ]] || \
        die "local MIPS assembler was not produced"
    note "Local MIPS binutils ready: $prefix"
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    main "$@"
fi
