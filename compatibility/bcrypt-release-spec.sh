#!/usr/bin/env bash
set -euo pipefail
file=.cache/compat/bcrypt-3.1.22.tar.gz
mkdir -p .cache/compat
test -f "$file" || curl -fsSL https://codeload.github.com/bcrypt-ruby/bcrypt-ruby/tar.gz/refs/tags/v3.1.22 -o "$file"
echo "645e2942b9cee298be894ac2052365ac5327ff6ff39bdac386774dd0d1301d07  $file" | shasum -a 256 -c -
root=$(mktemp -d .cache/compat/bcrypt.XXXXXXXX)
trap 'rm -rf "$root"' EXIT
mkdir -p "$root/native/bcrypt"
tar -xzf "$file" -C "$root/native/bcrypt" --strip-components=1 bcrypt-ruby-3.1.22/spec
bash compatibility/rspec.sh
cp -R .cache/compat/rspec "$root/"
cp compatibility/bcrypt-spec.rb "$root/"
"${GRUBY:-gruby}" -root "$root" -e '
  ENV["HOME"] = "/tmp"
  raise unless GRUBY_NATIVE_GEMS.fetch("bcrypt") == "3.1.22"
  puts eval(File.read("/bcrypt-spec.rb"), binding, "/bcrypt-spec.rb")
'
