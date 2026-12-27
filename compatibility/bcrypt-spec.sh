#!/usr/bin/env bash
set -eu
root=.cache/rails-sdk/current
test -f "$root/.wasmify/gems/bcrypt/spec/spec_helper.rb" || { echo 'Build the Rails profile with python3 compatibility/run.py rails/rails first.' >&2; exit 1; }
bash compatibility/rspec.sh
node --no-warnings compatibility/check.mjs "$root" --bcrypt-spec
