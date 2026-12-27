#!/usr/bin/env bash
set -euo pipefail
mkdir -p .cache/compat/rspec
while read -r sha name;do
 file=".cache/$name.gem"
 if ! test -f "$file";then curl -fsSL "https://rubygems.org/downloads/$name.gem" -o "$file";fi
 echo "$sha  $file" | shasum -a 256 -c -
 mkdir -p ".cache/compat/rspec/$name"
 tar -xOf "$file" data.tar.gz | tar xzf - -C ".cache/compat/rspec/$name" lib
done < compatibility/rspec.sha256
