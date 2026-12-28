#!/usr/bin/env bash
# The default runtime stays untouched. Reuse the dedicated module for this lock.
set -eu
sdk=${RUBY_WASM:-../ruby-wasm}
out=.cache/locked-sdk
lock=.cache/oss-guest/url/Gemfile.lock
if ! test -s "$out/current/lock.sha256" || ! test "$(cat "$out/current/lock.sha256")" = "$(shasum -a 256 "$lock" | cut -d' ' -f1)" || test "${REBUILD_NATIVE:-0}" = 1; then
  ../go-ruby/bin/gruby ext build -sdk "$sdk" -lock "$lock" -output "$out"
fi
# This locked build places the CRuby interpreter loop in p14.
export GRUBY_VM_PACKAGE=p14
bash ../go-ruby/bundle.sh "$out/current"
