#!/usr/bin/env bash
set -eu
sdk=.cache/integration/bcrypt-sdk
lock=sinatra/databases/Gemfile.lock
bash rails-url-shortener/native.sh "$lock" "$sdk"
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
