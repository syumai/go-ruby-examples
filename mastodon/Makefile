.DEFAULT_GOAL := build
GRUBY ?= gruby
RUBY ?= ruby
export GRUBY RUBY
export COREPACK_ENABLE_DOWNLOAD_PROMPT := 0

.PHONY: build run test test-browser test-federation clean
build:
	python3 prepare.py
	"$(GRUBY)" rack build -root .local/guest -workers 1 -max-memory 1073741824 -I /vendor/rack-3.2.9/lib -env RAILS_ENV=production -env RACK_ENV=production -o server /config.ru
	./server licenses -strict > .local/notices.txt

run:
	@exec ./server

test:
	python3 test.py

test-federation:
	python3 federation.py

test-browser:
	python3 test.py --browser


clean:
	rm -rf .local server
