GRUBY ?= gruby
export GRUBY

.PHONY: build run test clean
build:
	"$$GRUBY" rack build $(if $(filter 1,$(PUREGO)),-purego) -o server -env APP_ENV=production -env RACK_ENV=production config.ru

run:
	@exec ./server

test:
	python3 test.py

clean:
	@if test -f server; then rm server; fi
