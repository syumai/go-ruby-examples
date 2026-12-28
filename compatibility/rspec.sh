#!/usr/bin/env bash
set -euo pipefail
rm -rf .cache/compat/rspec
"${GRUBY:-gruby}" gem install -dir .cache/compat/rspec compatibility/gems.txt
