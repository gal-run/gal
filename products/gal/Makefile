# GAL: the command, the services and the web app. Needs Rust 1.88, Go 1.26 and Node 24.
.DEFAULT_GOAL := help
.PHONY: help build test run

help: ## list the targets
	@awk -F':.*## ' '/^[a-z]+:.*## /{printf "  %-6s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

build: ## the gal command, the three services and the web app
	cd cli && cargo build --release --locked
	cd services && go build -buildvcs=false -o bin/ ./configurations-api ./enforcements-api ./governance-api
	cd web && npm ci --no-fund --no-audit && npm run build

test: build ## all tests; those of the web app run against the real services
	cd cli && cargo test --locked
	cd services && go vet ./... && go test ./...
	cd web && npm test

run: build ## the services and the web app, on http://127.0.0.1:3000 (Ctrl+C stops them all)
	@all=; for s in services/bin/*; do $$s & all="$$all $$!"; done; trap 'kill $$all 2>/dev/null' EXIT INT TERM; cd web && npm start
