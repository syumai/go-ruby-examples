# Native extension compatibility

The [project list](projects.txt) pins each upstream repository, commit and
Gemfile.lock SHA-256, followed by the SHA-256 of the expected build plan. The [source pins](extensions.lock) cover the supported
WASI extensions in those lockfiles, including older projects without
Bundler CHECKSUMS. Keep both files under review when updating dependencies.

From go-ruby-examples with gruby installed and a sibling ruby-wasm checkout, use
Python 3.12+, Node 22+, unzip and the SDK prerequisites. The build executes
trusted third-party extconf.rb scripts and Makefiles on the host.

```sh
make native-plan
make -C ../ruby-wasm wasm
make native-compat
# Run one project, or repeat checks against cached reactors
python3 compatibility/run.py rails/rails
python3 compatibility/run.py --reuse
```

Each project gets a separate WASI reactor. The test compares its embedded
version map and loaded static features against the generated plan, exercises
JSON, date arithmetic, decimal arithmetic, StringIO and StringScanner, and
checks SQLite queries, MessagePack, ERB and both Prism parsers where present.
It supplies the pure Ruby logger 1.7.0 dependency for RBS. Cache reuse verifies
the lock and extension manifest. Rebuild after changing SDK or compiler code.
The tests run in Node WASI and cover supported native extensions only. They
do not boot these applications or run their full test suites. For an
end-to-end Rails app running under Go, see [URL Shortener](../rails-url-shortener/README.md).

## Upstream gem suites

Run `make bcrypt-release-spec` with standard gruby to run the three upstream
RSpec files from bcrypt 3.1.22 against the embedded C extension.

Run `make bcrypt-spec` after building the rails/rails profile. It runs the
three upstream RSpec files against the exact bcrypt Git revision selected by
Rails. The calibration example measures elapsed time. Run it separately from
parallel SDK builds.

Run `make nio-spec` for the nio4r 2.7.5 ByteBuffer and Selector examples
supported by the Go guest. The [filter](nio-spec.rb) excludes TCP buffer
I/O. Wakeup and peer closure run on cooperative Fibers without OS threads.
This harness disables
RSpec status-file locking because the guest does not provide flock.
