# Ruby library examples

## Build

Use Go 1.27.5+ and run these commands here.

```sh
go install github.com/syumai/go-ruby/cmd/gruby@latest
gruby build -o examples main.rb
```

gruby downloads the versions in [gems.txt](gems.txt), checks their SHA-256
digests and compiles the application, dependencies and CRuby into `./examples`.
GNU Make users can also run `make build`. Rebuild after source changes. Once the Go and gem caches are populated,
`GRUBY_OFFLINE=1 GOPROXY=off make build` works offline. Run `make clean` to remove build outputs.

Use `make build PUREGO=1` to omit all external gem C extensions.

## Run

```sh
./examples
./examples storage.rb
```

The first command runs all seven [scripts](lib/). The second selects one.
During development, run `gruby run main.rb storage.rb` directly.
Copy just `examples` to a compatible machine. It embeds CRuby, Ruby files
and gems. `make run FILE=storage.rb` runs the existing executable.

## Test

`make test` runs all scripts and stops on errors. Use `./examples licenses`
to print notices. Before distributing the executable, review the GPL terms
of colorize and supply corresponding source. The original colorize gem
is available in the gruby download cache.
