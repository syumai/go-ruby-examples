.DEFAULT_GOAL := run
EXAMPLE := rails-url-shortener
# Offline commands. Keep all extracted files under this example.
export CGO_ENABLED := 0
export GOWORK := off
export GOENV := off
export GOPROXY := off
export GOSUMDB := off
export GOTOOLCHAIN := local
export GOFLAGS := -mod=vendor -buildvcs=false -trimpath
export GOTELEMETRY := off
ADDR ?= 127.0.0.1:9292
export EXAMPLE
flags = $(shell cd .local/vendor/github.com/syumai/go-ruby && sh flags.sh)
.PHONY: run test build stage clean
.local/ready: runtime.tar.gz guest.tar.gz
	mkdir -p .local
	@if test -f .local/ready; then rm -r .local && mkdir .local; fi
	tar -xzf runtime.tar.gz -C .local
	tar -xzf guest.tar.gz -C .local
	touch $@

clean:
	@if test -d .local; then rm -r .local; fi
export GRUBY_VM_PACKAGE := p14
build: .local/ready
	mkdir -p .local/results .local/bin
	cp serve.go .local/
	cp -R host .local/.cache/oss-guest/
	(echo 'ENV["BUNDLE_WITHOUT"] = "development:test"'; cat host/boot.rb) >.local/.cache/oss-guest/host/boot.rb
	@cd .local && go build $(flags) -o bin/shortener .
run: build
	cd .local && exec bin/shortener -addr "$(ADDR)" -data-dir "$(DATA_DIR)"
test: build
	@cd .local && go build $(flags) -o bin/gruby ./cmd/gruby
	cd .local && OFFLINE_EXAMPLE=1 GRUBY=bin/gruby python3 ../verify.py
