.DEFAULT_GOAL := run
EXAMPLE := rails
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
SOURCES := config.ru app config db log tmp Gemfile
stage: .local/ready
	mkdir -p .local/app/$(EXAMPLE)
	cp -R $(SOURCES) .local/app/$(EXAMPLE)/
	cp runner.go.in .local/main.go
	cp runner_test.go.in .local/main_test.go

build: stage
	@cd .local && go build $(flags) -o serve .

run: build
	cd .local && exec ./serve -addr "$(ADDR)" -data-dir "$(DATA_DIR)"

test: stage
	@cd .local && go test $(flags) -count=1 -v .
