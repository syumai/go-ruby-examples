GRUBY ?= gruby
export GRUBY
ADDR ?= 127.0.0.1:9292
export ADDR DATA_DIR

.PHONY: build run test clean
build: clean
	@"$$GRUBY" serve -h >/dev/null 2>&1 || { echo 'Install gruby with serve support'; exit 1; }
	mkdir -p .local/app/rails
	tar -xzf guest.tar.gz -C .local
	cp -R config.ru Gemfile app config db log tmp .local/app/rails/
	touch .local/ready

clean:
	@if test -d .local; then rm -r .local; fi

run:
	@exec ./run

test:
	python3 test.py
