WANGC   ?= wangc
PREFIX  ?= $(HOME)/.local/bin

.PHONY: all build install test clean

all: build

build:
	$(WANGC) build --strip src/mdlp.wg -o mdlp

install: build
	mkdir -p $(PREFIX)
	cp mdlp $(PREFIX)/mdlp
	@echo "Installed mdlp to $(PREFIX)/mdlp"

test: build
	sh tests/smoke.sh

clean:
	rm -f mdlp
