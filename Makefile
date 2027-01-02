.PHONY: complexity check test install verify-install

export PYTHONDONTWRITEBYTECODE := 1
export PYTHONPYCACHEPREFIX := /tmp/beonux-recovery-pycache
DESTDIR ?=
PREFIX ?= /usr
BASE = $(DESTDIR)$(PREFIX)
# mkinitcpio and pacman look for these only here, whatever the prefix is.
HOOKS = $(DESTDIR)/usr/lib/initcpio

# How hard each function is to read. Needs rust-code-analysis-cli 0.0.25.
complexity:
	@python3 -I scripts/complexity_check.py

check:
	@python3 scripts/check-diagrams.py
	@python3 scripts/check-readme.py
	@python3 scripts/check-name.py
	@python3 scripts/check_names.py
	@python3 -I scripts/check_links.py
	@python3 -I scripts/check_versions.py
	@bash -n bin/beonux-recovery
	@bash -n scripts/build-recovery-uki.sh
	@bash -n mkinitcpio/beonux-recovery.conf
	@bash -n mkinitcpio/hooks/beonux-recovery
	@bash -n mkinitcpio/install/beonux-recovery
	@bash -n pkg/arch/PKGBUILD
	@python3 -I scripts/check_inventory.py
	@bash -n scripts/release.sh scripts/try_package.sh
	@echo "[check] beonux-recovery checks passed."

test: check
	@python3 -m unittest discover -s tests -v
	@$(MAKE) verify-install
	@echo "[test] beonux-recovery tests passed."

# There is nothing to compile. Recipes for packages call it like this in every repository.
build:

test-package:
	@bash bin/beonux-recovery --version

# mkinitcpio, pacman and the program that builds the recovery system get the place that the prefix gives.
install:
	@install -Dm755 bin/beonux-recovery "$(BASE)/bin/beonux-recovery"
	@install -Dm755 scripts/build-recovery-uki.sh "$(BASE)/libexec/beonux-recovery/build-recovery-uki.sh"
	@install -Dm644 efi/beonux-recovery.conf "$(BASE)/share/beonux-recovery/loader-entry.conf"
	@install -Dm644 man/beonux-recovery.8 "$(BASE)/share/man/man8/beonux-recovery.8"
	@install -Dm644 -t "$(BASE)/share/licenses/beonux-recovery" LICENSES/GPL-3.0-or-later.txt LICENSES/MIT.txt LICENSES/Apache-2.0.txt
	@install -Dm644 completions/beonux-recovery.bash "$(BASE)/share/bash-completion/completions/beonux-recovery"
	@install -Dm644 completions/beonux-recovery.fish "$(BASE)/share/fish/vendor_completions.d/beonux-recovery.fish"
	@install -Dm644 completions/_beonux-recovery "$(BASE)/share/zsh/site-functions/_beonux-recovery"
	@install -Dm644 mkinitcpio/beonux-recovery.conf "$(DESTDIR)/etc/mkinitcpio.d/beonux-recovery.conf"
	@install -Dm644 mkinitcpio/hooks/beonux-recovery "$(HOOKS)/hooks/beonux-recovery"
	@install -Dm644 mkinitcpio/install/beonux-recovery "$(HOOKS)/install/beonux-recovery"
	@install -Dm644 pacman/90-beonux-recovery.hook "$(DESTDIR)/usr/share/libalpm/hooks/90-beonux-recovery.hook"
	@sed -i -e 's|/usr/bin/beonux-recovery|$(PREFIX)/bin/beonux-recovery|g' \
		-e 's|= usr/bin/beonux-recovery|= $(patsubst /%,%,$(PREFIX))/bin/beonux-recovery|' \
		-e 's|/usr/libexec/beonux-recovery|$(PREFIX)/libexec/beonux-recovery|' \
		"$(DESTDIR)/etc/mkinitcpio.d/beonux-recovery.conf" "$(HOOKS)/hooks/beonux-recovery" \
		"$(HOOKS)/install/beonux-recovery" "$(DESTDIR)/usr/share/libalpm/hooks/90-beonux-recovery.hook"

# Takes away what `make install` has put there, and no file of anybody else.
uninstall:
	@rm -f "$(BASE)/share/bash-completion/completions/beonux-recovery" \
		"$(BASE)/share/fish/vendor_completions.d/beonux-recovery.fish" \
		"$(BASE)/share/zsh/site-functions/_beonux-recovery" \
		"$(BASE)/bin/beonux-recovery" "$(BASE)/libexec/beonux-recovery/build-recovery-uki.sh" \
		"$(BASE)/share/beonux-recovery/loader-entry.conf" "$(BASE)/share/man/man8/beonux-recovery.8" \
		"$(BASE)/share/licenses/beonux-recovery/GPL-3.0-or-later.txt" "$(BASE)/share/licenses/beonux-recovery/MIT.txt" "$(BASE)/share/licenses/beonux-recovery/Apache-2.0.txt" \
		"$(DESTDIR)/etc/mkinitcpio.d/beonux-recovery.conf" "$(HOOKS)/hooks/beonux-recovery" \
		"$(HOOKS)/install/beonux-recovery" "$(DESTDIR)/usr/share/libalpm/hooks/90-beonux-recovery.hook"
	@for folder in libexec/beonux-recovery share/beonux-recovery share/licenses/beonux-recovery; do \
		[ ! -d "$(BASE)/$$folder" ] || rmdir --ignore-fail-on-non-empty "$(BASE)/$$folder"; \
	done

verify-install:
	@$(MAKE) --no-print-directory verify-prefix PREFIX=/usr/local
	@$(MAKE) --no-print-directory verify-prefix PREFIX=/usr

verify-prefix:
	@stage="$$(mktemp -d)" && trap 'rm -rf "$$stage"' EXIT && \
		$(MAKE) --no-print-directory install DESTDIR="$$stage" && \
		python3 -I scripts/check_install.py "$$stage" "$(PREFIX)" && \
		python3 -I scripts/check_manual.py man/beonux-recovery.8 "$$stage$(PREFIX)/bin/beonux-recovery" && \
		python3 -I scripts/check_completions.py "$$stage$(PREFIX)/bin/beonux-recovery" && \
		python3 -I scripts/check_snippets.py "beonux-recovery=$$stage$(PREFIX)/bin/beonux-recovery --help" && \
		$(MAKE) --no-print-directory uninstall DESTDIR="$$stage" && \
		{ test -z "$$(find "$$stage" -type f)" || { echo "uninstall leaves files behind" >&2; exit 1; }; }

.PHONY: build test-package uninstall verify-prefix

# How long a person waits for the list of systems and for the way back, with ten systems on the disk.
.PHONY: bench
bench:
	@python3 -I scripts/measure.py

.PHONY: coverage
coverage:
	@python3 scripts/coverage.py

.PHONY: sbom
sbom:
	@python3 scripts/sbom.py --verify

# What is proved about the way back, checked by Lean. No gap and no assumption of our own.
.PHONY: lean
lean:
	@! grep -rnwE "sorry|admit|axiom|native_decide" proofs --include="*.lean" --exclude-dir=.lake
	@PATH="$$HOME/.elan/bin:$$PATH" bash -c "cd proofs && lake build"

# Every file names its licence.
.PHONY: licences
licences:
	@reuse lint --quiet
