ENV["HOME"] = "/tmp"
$LOAD_PATH.unshift("/spec", *Dir["/rspec/*/lib"])
require "rspec/core"
require "spec_helper"
# WASI has no flock for RSpec status persistence.
RSpec.configuration.example_status_persistence_file_path = nil
# Run the two blocking selector specs with cooperative fibers. TCP requires guest sockets.
require_relative "cooperative"
RSpec.configure do |config|
  config.filter_run_excluding(full_description: /NIO::ByteBuffer I\/O/)
end
exit RSpec::Core::Runner.run(%w[/spec/nio/selector_spec.rb /spec/nio/bytebuffer_spec.rb])
