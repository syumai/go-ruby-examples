GRUBY ?= gruby
export GRUBY FILE

.PHONY: build run test clean
build:
	@if test -d .local; then rm -r .local; fi
	mkdir -p .local/app/libraries
	cp LICENSE .local/app/
	"$$GRUBY" gem install -dir .local/app/vendor gems.txt
	cp *.rb .local/app/libraries/
	cp launcher/main.rb .local/app/
	cp LICENSE.minitest $$(echo .local/app/vendor/minitest-*)/LICENSE
	"$$GRUBY" build -root .local/app -o examples main.rb

run:
	@exec ./examples $${FILE:+"$$FILE"}

test:
	./examples

clean:
	@if test -d .local; then rm -r .local; fi
	@if test -f examples; then rm examples; fi
