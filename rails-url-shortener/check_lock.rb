# Exercise standalone gruby's Bundler setup without loading native features.
require "rack"
abort "wrong interpreter" unless RUBY_PLATFORM == "wasm32-wasi"
abort "unfrozen lock" unless Bundler.frozen_bundle?
abort "wrong archive variant" unless Bundler.local_platform.to_s == "arm64-darwin"
locked = Bundler.locked_gems
specs = Bundler.load.specs
expected = ENV["BUNDLE_WITHOUT"] == "development:test" ? 70 : 88
abort "expected #{expected} specs, got #{specs.size}" unless specs.size == expected
if expected == 70
  %w[brakeman bundler-audit rubocop-rails-omakase].each do |tool|
    abort "packaged excluded #{tool}" unless Dir["/locked/gems/#{tool}-*", "/locked/specifications/#{tool}-*"].empty?
  end
end
names = locked.specs.map(&:full_name)
specs.each do |spec|
  next if spec.name == "bundler"
  abort "unlocked #{spec.full_name}" unless names.include?(spec.full_name)
end
abort unless Rack.release == "3.2.7"
abort unless Gem.loaded_specs.fetch("sqlite3").full_name == "sqlite3-2.9.6-arm64-darwin"
puts "#{specs.size} locked specs, Rack #{Rack.release}"
