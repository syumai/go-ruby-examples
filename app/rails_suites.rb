require_relative "setup"
$LOAD_PATH.unshift("/rails_support")
require "rubygems"
require "bundled_gems"
require "cgi/escape"
require "i18n"
ENV["MT_CPU"] = "0"
ENV["MT_NO_PLUGINS"] = "1"
ENV["PARALLEL_WORKERS"] = "1"

require "minitest"
Minitest::Assertions.diff = nil # No external diff executable on WASI.
component = ARGV.shift
source = component == "activerecord_sqlite" ? "activerecord" : component
source = "activemodel" if component == "activemodel_railtie"
tests = "/tests/rails/#{source}/test"
$LOAD_PATH.unshift(tests)
require "cooperative" unless component == "activesupport"
files = case component
when "activesupport"
  require "calendar"
  require "ordered_maps"
  core = %w[array_inquirer concern configurable string_inquirer ordered_hash ordered_options inflector]
  core.map { |name| "#{tests}/#{name}_test.rb" } +
    Dir["#{tests}/core_ext/{array/*,integer_ext,enumerable,hash_ext,bigdecimal,duration,erb_util}_test.rb"]
when "activemodel"
  Dir["#{tests}/cases/{*,validations/*}_test.rb"] - ["#{tests}/cases/railtie_test.rb"]
when "activemodel_railtie"
  # suites.py starts a fresh gruby for each method. Avoid a nested fork.
  method = ARGV.fetch(0)
  ARGV.replace(["--name", method])
  require "active_support/testing/isolation"
  ActiveSupport::Testing::Isolation.singleton_class.send(:remove_method, :included)
  require "cases/railtie_test"
  raise "Unknown isolated test" unless RailtieTest.method_defined?(method)
  ActiveSupport::Testing::Isolation.send(:remove_method, :run)
  ["#{tests}/cases/railtie_test.rb"]
when "actionpack"
  Dir["#{tests}/journey/**/*_test.rb"] +
    %w[request response cookies].map { |n| "#{tests}/dispatch/#{n}_test.rb" }
when "railties"
  %w[initializable paths version rails_health_controller rack_logger rack_silence_request].map { |n| "#{tests}/#{n}_test.rb" }
when "activejob"
  %w[callbacks job_serialization queue_naming queue_priority rescue serializers timezones translation].map { |n| "#{tests}/cases/#{n}_test.rb" }
when "actionview"
  %w[capture_helper number_helper output_safety_helper erb_util partial_iteration text_helper].map { |n| "#{tests}/template/#{n}_test.rb" }
when "activerecord_sqlite"
  $LOAD_PATH.unshift("/rails_support/sqlite")
  require "calendar"
  %w[quoting collation transaction].map { |n| "#{tests}/cases/adapters/sqlite3/#{n}_test.rb" }
when "activerecord"
  require "active_support/core_ext/big_decimal/conversions"
  Dir["#{tests}/cases/arel/**/*_test.rb"]
else
  raise "Unknown Rails component"
end
raise 'No upstream tests' if files.empty?
puts "Loaded suite #{component}: #{files.length} files"
files.each { |file| require file }
