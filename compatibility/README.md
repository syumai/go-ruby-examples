# Native extension compatibility

The [project list](projects.txt) pins each upstream repository, commit and
Gemfile.lock SHA-256, followed by the SHA-256 of the expected build plan. The [source pins](extensions.lock) cover the supported
WASI extensions in those lockfiles, including older projects without
Bundler CHECKSUMS. Keep both files under review when updating dependencies.

From go-ruby-examples with sibling ruby-wasm and go-ruby checkouts, use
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
