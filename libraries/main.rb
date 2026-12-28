require "rubygems"
files = Dir["/lib/*.rb"].sort
unless ARGV.empty?
  selected = "/lib/#{ARGV.shift}"
  abort "Unknown example" unless files.include?(selected)
  files = [selected]
end
files.each do |file|
  puts File.basename(file)
  load file
end
