ENV["RAILS_ENV"] = "test"
ENV["SECRET_KEY_BASE"] = "a" * 128
require_relative "boot"
$LOAD_PATH.unshift("/url/test")
require "minitest"
Minitest::Assertions.diff = nil
files = Dir["/url/test/**/*_test.rb"].sort
puts files
files.each { |file| require file }
