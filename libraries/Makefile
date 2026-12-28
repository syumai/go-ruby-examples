GRUBY ?= gruby
export GRUBY FILE

.PHONY: build run test clean
build:
	"$$GRUBY" build -o examples main.rb

run:
	@exec ./examples $${FILE:+"$$FILE"}

test:
	./examples

clean:
	@if test -f examples; then rm examples; fi
