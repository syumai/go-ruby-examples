# Ruby library examples

## Build

Use Go 1.26+, GNU Make and [gruby](https://github.com/syumai/go-ruby#build-a-standalone-binary)
with `gem install` and `build` support. Run here.

```sh
make build
```

gruby downloads the versions in [gems.txt](gems.txt), checks their SHA-256
digests and compiles the application, dependencies and CRuby into `./examples`.
Rebuild after source changes. Once the Go and gem caches are populated,
`GRUBY_OFFLINE=1 GOPROXY=off make build` works offline. Keep data outside
the temporary `.local/` directory. Run `make clean` to remove build outputs.

## Run

```sh
./examples
./examples storage.rb
```

The first command runs all seven scripts. The second selects one.
Copy just `examples` to a compatible machine. It embeds CRuby, Ruby files
and gems. `make run FILE=storage.rb` runs the existing executable.

## Test

`make test` runs all scripts and stops on errors. Use `./examples licenses`
to print notices. Before distributing the executable, review the GPL terms
of colorize and supply corresponding source. The original colorize gem
is available in the gruby download cache.
