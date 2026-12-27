require "rubygems/package"
repo = ARGV.shift
ARGV.each do |path|
  spec = Gem::Package.new(path).spec
  raise path unless File.basename(path, ".gem") == spec.full_name
  # Stage the Ruby layer only. Native features are supplied by the WASI image.
  spec.extensions = []
  File.write(File.join(repo, "specifications", "#{spec.full_name}.gemspec"), spec.to_ruby_for_cache)
end
