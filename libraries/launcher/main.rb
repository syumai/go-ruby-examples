$LOAD_PATH.unshift(*Dir["/vendor/*/lib"].sort)
$LOAD_PATH.unshift(*Dir["/vendor/concurrent-ruby-*/lib/concurrent-ruby"])
require "rubygems"
files = Dir["/libraries/*.rb"].sort
unless ARGV.empty?
  selected = "/libraries/#{ARGV.shift}"
  abort "Unknown example" unless files.include?(selected)
  files = [selected]
end
files.each do |file|
  puts File.basename(file)
  load file
end
