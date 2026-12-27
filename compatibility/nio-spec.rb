ENV["HOME"] = "/tmp"
$LOAD_PATH.unshift("/spec", *Dir["/rspec/*/lib"])
require "rspec/core"
require "spec_helper"
# WASI has no flock for RSpec status persistence.
RSpec.configuration.example_status_persistence_file_path = nil
# TCPServer and blocking cross-thread wakeups are outside this WASI backend.
RSpec.configure do |config|
  config.filter_run_excluding(full_description: /NIO::ByteBuffer I\/O|wakes up if signaled to from another thread|selects closed IO objects/)
end
exit RSpec::Core::Runner.run(%w[/spec/nio/selector_spec.rb /spec/nio/bytebuffer_spec.rb])
