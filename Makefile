SHELL := /bin/sh
.DEFAULT_GOAL := help
export NAME
export PYTHONPATH := scripts
export PYTHONDONTWRITEBYTECODE := 1
PORT ?= 1111
FILES = static/main.css static/js/*.js scripts/*.mjs tests/*.mjs package.json .github/workflows/*.yml
.PHONY: help setup doctor dev serve build check test test-content test-links test-browser screenshots optimize format lint clean release experiment publication indexes

help: ## Show available targets
	@awk -F ':.*## ' '/^[a-z-]+:.*## / {printf "%-18s %s\n",$$1,$$2}' Makefile

doctor: ## Report required and optional tools
	@for tool in zola python3 git make tar node npm magick caddy docker; do printf '%-10s ' "$$tool"; command -v "$$tool" || echo absent; done

setup: doctor ## Check the build toolchain and prepare indexes
	@zola --version
	@python3 -c 'import tomllib'
	@$(MAKE) indexes

indexes: ## Derive JSON and Atom from validated metadata
	python3 scripts/catalog.py --write

dev: indexes ## Live reload on localhost (PORT=1111)
	zola serve --force --output-dir artifacts/dev --port $(PORT) --extra-watch-path data

serve: build ## Preview production files with the custom 404
	python3 scripts/serve.py $(PORT)

build: indexes ## Generate production files in public/
	zola build

test-content: ## Validate records including drafts
	python3 scripts/catalog.py

test-links: build ## Audit rendered HTML, internal links and feeds
	python3 tests/check.py

test: test-links ## Test production output and isolated publishing fixtures
	python3 tests/projects_test.py
	python3 tests/fixtures.py

check: test ## Run the dependency-light verification suite

test-browser: build ## Run Playwright and axe (npm ci required)
	node tests/browser.mjs

screenshots: build ## Capture screenshots and regenerate social.png (Playwright)
	node tests/browser.mjs --screenshots
	cp static/social.png public/social.png

optimize: ## Produce WebP plates and favicon PNGs with ImageMagick
	sh scripts/optimize.sh

format: ## Format CSS, JS, CI and package manifest (npm ci required)
	node_modules/.bin/prettier --write $(FILES)

lint: test-content ## Verify formatting and JavaScript syntax (npm ci required)
	node_modules/.bin/prettier --check $(FILES)
	@for f in static/js/*.js scripts/*.mjs tests/*.mjs; do node --check "$$f" || exit 1; done

clean: ## Remove generated site, indexes and local artifacts
	rm -rf public artifacts static/atom.xml static/research.json

release: check ## Archive verified static files locally
	mkdir -p artifacts
	tar -czf artifacts/moist-research.tar.gz -C public .

experiment publication: ## Create a draft bundle with NAME="Title"
	python3 scripts/new.py $@
