#!/usr/bin/env bash
# Use the same go-ruby release as the installed gruby. Keep the generated
# module beside its executable so gruby can build the standalone server.
set -euo pipefail
lock=${1:-url/Gemfile.lock}
out=${2:-.runtime}
sdk=${RUBY_WASM:-../ruby-wasm}
cli=${GRUBY:-gruby}
module=github.com/syumai/go-ruby
version=$(go version -m "$(command -v "$cli")" | awk -v m="$module" '$1=="mod" && $2==m {print $3}')
if test -n "${GRUBY_SOURCE:-}"; then
  test -f "$GRUBY_SOURCE/bundle.sh" || { echo "Missing bundle.sh in GRUBY_SOURCE" >&2; exit 1; }
elif [[ $version == v* ]]; then
  src=$(go mod download -json "$module@$version" | python3 -c 'import json,sys; print(json.load(sys.stdin)["Dir"])')
else
  echo 'Install a versioned gruby or set GRUBY_SOURCE to its source directory.' >&2
  exit 1
fi
if ! test -s "$out/current/build/internal/internal/wasm2go/data.bin" ||
   ! test -s "$out/current/lock.sha256" ||
   test "$(cat "$out/current/lock.sha256")" != "$(shasum -a 256 "$lock" | cut -d' ' -f1)" ||
   test "${REBUILD_NATIVE:-0}" = 1; then
  "$cli" ext build -sdk "$sdk" -lock "$lock" -output "$out"
fi
if test -n "${GRUBY_SOURCE:-}"; then
  exec bash "$GRUBY_SOURCE/bundle.sh" "$out/current"
fi
# bundle.sh copies files before patching them. The Go module cache is read-only.
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp -R "$src/." "$work/"
chmod -R u+w "$work"
bash "$work/bundle.sh" "$out/current"
