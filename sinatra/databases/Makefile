GRUBY ?= gruby
export GRUBY

.PHONY: build run test clean
build:
	@if test -d .local; then rm -r .local; fi
	mkdir -p .local/app/databases
	cp LICENSE .local/app/
	"$$GRUBY" gem install -dir .local/app/vendor gems.txt
	cp -R config.ru .local/app/databases/
	"$$GRUBY" rack build -root .local/app -o server \
	  -I '/vendor/*/lib' -env APP_ENV=production -env RACK_ENV=production -env GRUBY_LOCAL=1 /databases/config.ru

run:
	@exec ./server

test:
	python3 test.py

.PHONY: integration
integration:
	bash test.sh python3 test.py --integration

clean:
	@if test -d .local; then rm -r .local; fi
	@if test -f server; then rm server; fi
