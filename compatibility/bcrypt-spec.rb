$LOAD_PATH.unshift("/stdlib", "/stdlib/#{RUBY_PLATFORM}", "/compat", *Dir["/rspec/*/lib"])
require "rbconfig"
require "stringio"
require "rspec/core"
output = StringIO.new
files = Dir["/native/bcrypt/spec/bcrypt/*_spec.rb"].sort
raise "incomplete bcrypt checkout" unless files.size == 3
status = RSpec::Core::Runner.run(files, output, output)
raise output.string if status != 0
raise "native bcrypt missing" unless $LOADED_FEATURES.include?("bcrypt_ext.so")
output.string
