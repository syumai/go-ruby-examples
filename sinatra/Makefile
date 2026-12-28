GRUBY ?= gruby
export GRUBY

.PHONY: build run test clean
build:
	@if test -d .local; then rm -r .local; fi
	mkdir -p .local/app/sinatra
	cp LICENSE .local/app/
	"$$GRUBY" gem install -dir .local/app/vendor gems.txt
	cp -R app.rb config.ru .local/app/sinatra/
	"$$GRUBY" rack build -root .local/app -o server \
	  -I '/vendor/*/lib' -env APP_ENV=production -env RACK_ENV=production /sinatra/config.ru

run:
	@exec ./server

test:
	python3 test.py

clean:
	@if test -d .local; then rm -r .local; fi
	@if test -f server; then rm server; fi
