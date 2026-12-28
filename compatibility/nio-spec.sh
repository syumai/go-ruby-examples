#!/usr/bin/env bash
set -euo pipefail
root=.cache/compat/nio
mkdir -p "$root"
file=.cache/compat/nio4r-2.7.5.tar.gz
test -f "$file" || curl -fsSL https://codeload.github.com/socketry/nio4r/tar.gz/refs/tags/v2.7.5 -o "$file"
echo "6b17580f7a84903b5c76a97bb926098cfeb012fd6189a0481f417df6d944d93f  $file" | shasum -a 256 -c -
tar -xzf "$file" -C "$root" --strip-components=1 nio4r-2.7.5/spec
bash compatibility/rspec.sh
cp -R .cache/compat/rspec "$root/"
cp app/rails_support/cooperative.rb "$root/"
cp compatibility/nio-spec.rb "$root/"
"${GRUBY:-gruby}" -root "$root" -e 'load "/nio-spec.rb"'
