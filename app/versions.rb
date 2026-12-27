require '/setup'
require 'rack/version'
require 'roda/version'
require 'sinatra/version'
require 'active_support/version'
require 'active_model/version'

versions = {
  'ruby' => RUBY_VERSION,
  'rack' => Rack.release,
  'roda' => Roda::RodaVersion,
  'sinatra' => Sinatra::VERSION,
  'activesupport' => ActiveSupport::VERSION::STRING,
  'activemodel' => ActiveModel::VERSION::STRING
}
expected = { 'ruby' => '4.1.0' }
File.foreach('/gems.txt') do |line|
  name, version = line.split
  expected[name] = version if versions.key?(name)
end
p versions
raise "Expected #{expected}" unless versions == expected
