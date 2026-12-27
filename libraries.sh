set -eu
"${GRUBY:-../go-ruby/bin/gruby}" -root app -e 'load "/versions.rb"'
for file in libraries/*.rb; do
    echo "$file"
    "${GRUBY:-../go-ruby/bin/gruby}" -root app -e "require '/setup'; require 'rubygems'" -e "$(cat "$file")"
done
