# Rack on go-ruby

For the same server workflow with four native C extensions, see
[the standalone SDK example](native/). This basic example needs no host Ruby.

## Build

Install [gruby](https://github.com/syumai/go-ruby#the-gruby-command) with Go 1.27.5+ and build from this directory.

```sh
go install github.com/syumai/go-ruby/cmd/gruby@latest
gruby rack build -o server -env APP_ENV=production -env RACK_ENV=production config.ru
```

gruby downloads the versions in [gems.txt](gems.txt), checks their SHA-256
digests and compiles the application, dependencies and CRuby into `./server`.
GNU Make users can also run `make build`. Rebuild after source changes. Once the Go and gem caches are populated,
`GRUBY_OFFLINE=1 GOPROXY=off make build` works offline. Run `make clean` to remove build outputs.

## Run

```sh
./server
```

Copy just `server` to another directory or machine with the same OS and
architecture. No gruby, Go, Ruby, gems or source tree are needed at runtime.
`make run` starts the existing binary. The default URL is http://127.0.0.1:9292.
Use `./server -addr 127.0.0.1:9293` for a different port. Stop with Ctrl-C.
Use `./server licenses` to print embedded notices.

In another shell try

```sh
curl 'http://127.0.0.1:9292/?name=Ruby'
```

## Test

After building, run the HTTP tests with Python 3.10+ (standard library).

```sh
make test
```
