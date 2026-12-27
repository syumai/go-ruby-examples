#!/usr/bin/env bash
set -eu
sdk=.cache/integration/bcrypt-sdk
lock=sinatra/databases/Gemfile.lock
if ! test -f "$sdk/current/build/internal/internal/wasm2go/data.bin.gz" || ! test "$(cat "$sdk/current/lock.sha256")" = "$(shasum -a 256 "$lock" | cut -d' ' -f1)" || test "${REBUILD_NATIVE:-0}" = 1; then
  ../go-ruby/bin/gruby ext build -sdk ../ruby-wasm -lock "$lock" -output "$sdk"
fi
bash ../go-ruby/bundle.sh "$sdk/current"
module=$(cd "$sdk/current/go-ruby" && pwd -P)
cp go.mod .cache/databases.mod
cp go.sum .cache/databases.sum
go mod edit -modfile=.cache/databases.mod "-replace=github.com/syumai/go-ruby=$module"
flags=()
while IFS= read -r flag; do
  flags+=("${flag//\'/}")
done < <(cd "$module" && sh flags.sh)
export CGO_ENABLED=0 GRUBY_NATIVE_BCRYPT=1
bash sinatra/databases/test.sh go test -modfile=.cache/databases.mod "${flags[@]}" -count=1 -v ./sinatra/databases
