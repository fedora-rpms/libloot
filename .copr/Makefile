SHELL := /bin/bash
outdir ?= $(CURDIR)
spec ?= libloot.spec

.PHONY: srpm
srpm:
	@set -eu; \
	spec_file="$(or $(spec),libloot.spec)"; \
	if [ -d "$$spec_file" ]; then spec_file="$$spec_file/libloot.spec"; fi; \
	spec_file=$$(realpath -e "$$spec_file"); \
	dir=$$(dirname "$$spec_file"); \
	mkdir -p "$(outdir)"; \
	output=$$(realpath "$(outdir)"); \
	for cmd in rpmbuild rpmspec curl python3 tar xz; do \
	    if ! command -v "$$cmd" >/dev/null; then \
	        dnf -y install rpm-build /usr/bin/curl python3 tar xz; break; \
	    fi; \
	done; \
	work=$$(mktemp -d); \
	trap 'rm -rf "$$work"' EXIT; \
	cd "$$work"; \
	cp "$$dir"/{prepare-crates.py,delegate-LICENSE-MIT.txt,fedora-offline-build.patch} .; \
	rpmspec -P "$$spec_file" > expanded.spec; \
	grep -E '^Source[01]:' expanded.spec | while read -r key url; do \
	    curl -fsSL --retry 4 -o "$${url##*#/}" "$${url%%#*}" || exit 1; \
	done; \
	sha256sum -c "$$dir/.copr/sources.sha256"; \
	tar -xOzf libloot-*.tar.gz --wildcards 'libloot-*/Cargo.lock' > Cargo.lock; \
	mkdir libloot-sources; \
	python3 "$$dir/.copr/fetch-crates.py" Cargo.lock libloot-sources; \
	tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -cJf libloot-sources.tar.xz libloot-sources; \
	rpmbuild -bs --define "_sourcedir $$work" --define "_srcrpmdir $$output" "$$spec_file"
