ENV["GEM_HOME"] = ENV["GEM_PATH"] = "/locked"
ENV["BUNDLE_FROZEN"] = "true"
ENV["BUNDLE_GEMFILE"] = "/url/Gemfile"
$LOAD_PATH.unshift("/host", "/rails_support", "/locked/gems/bundler-4.0.9/lib")
ENV["DISABLE_BOOTSNAP"] = "1"
ENV["MT_CPU"] = "0"
ENV["MT_NO_PLUGINS"] = "1"
ENV["PARALLEL_WORKERS"] = "1"
ENV["DATABASE_URL"] ||= "sqlite3:/url/storage/#{ENV.fetch("RAILS_ENV")}.sqlite3?reaping_frequency=0"

require "rubygems"
Gem.clear_paths
require "error_highlight"
require "bundler"
# Only the Ruby files from this locked variant are installed. The process
# still reports RUBY_PLATFORM as wasm64-wasi and uses statically linked code.
platform = Gem::Platform.new("arm64-darwin")
Gem.platforms = [Gem::Platform::RUBY, platform]
Bundler.define_singleton_method(:local_platform) { platform }

Dir.chdir("/url")
original = %w[Gemfile Gemfile.lock].to_h { |f| [File.absolute_path(f), File.binread(f)] }
verify_files = -> { original.each { |path, data| raise "changed #{path}" unless File.binread(path) == data } }
at_exit { verify_files.call }

# Load gruby’s parser before Bundler adds the Darwin native gem to the path.
require "nokogiri"
require "bundler/setup"
$LOAD_PATH.unshift("/host", "/rails_support")
# The HTTP listener lives in Go. Neither native server nor debugger runs here.
Bundler.definition.dependencies.each do |dep|
  dep.define_singleton_method(:autorequire) { [] } if %w[puma debug].include?(dep.name)
end
require "json"
require "/url/config/application"
# Keep unused Action Cable websocket dependencies out of this HTTP-only guest.
Rails.application.config.before_initialize { Rails.application.config.eager_load = false } if Rails.env.production?
require "/url/config/environment"
ActiveRecord::Schema.verbose = false
ActiveRecord::Base.connection_pool.migration_context.migrate

verify_files.call
raise "not frozen" unless Bundler.frozen_bundle?
raise "unexpected lockfile" unless Bundler.default_lockfile.to_s == "/url/Gemfile.lock"
locked = Bundler.locked_gems
raise "Bundler mismatch" unless locked.bundler_version.to_s == Bundler::VERSION
specs = Bundler.load.specs
raise "incomplete bundle" unless specs.size == (ENV["BUNDLE_WITHOUT"] == "development:test" ? 70 : 88)
specs.each do |spec|
  next if spec.name == "bundler"
  raise "unlocked #{spec.full_name}" unless locked.specs.any? { |s| s.full_name == spec.full_name }
end
versions = { "rails" => Rails.version, "rack" => Rack.release, "sqlite3" => SQLite3::VERSION, "json" => JSON::VERSION }
versions.each do |name, version|
  raise "#{name} mismatch: #{version}" unless Gem.loaded_specs.fetch(name).version.to_s == version
end
GRUBY_NATIVE_GEMS.each do |name, version|
  if ENV["BUNDLE_WITHOUT"] && !Gem.loaded_specs.key?(name)
    raise "unlocked native gem #{name}" unless locked.specs.any? { |s| s.name == name && s.version.to_s == version }
    next
  end
  raise "wrong native version for #{name}" unless Gem.loaded_specs.fetch(name).version.to_s == version
end
raise "unexpected SQLite library" unless SQLite3::SQLITE_LOADED_VERSION == "3.53.2"
if Rails.env.test?
  puts "Native gems: #{GRUBY_NATIVE_GEMS.inspect}"
  puts "SQLite #{SQLite3::SQLITE_LOADED_VERSION}"
  puts "Bundler #{Bundler::VERSION}, frozen, #{Bundler.default_lockfile}, #{specs.size} specs"
  puts versions.inspect
end
