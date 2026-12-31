.PHONY: complexity check test install verify-install

export PYTHONDONTWRITEBYTECODE := 1
export PYTHONPYCACHEPREFIX := /tmp/beonux-recovery-pycache
DESTDIR ?=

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
	@bash -n PKGBUILD
	@python3 -m py_compile scripts/check-readme.py tests/test_recovery.py
	@echo "[check] beonux-recovery checks passed."

test: check
	@python3 -m unittest discover -s tests -v
	@$(MAKE) verify-install
	@echo "[test] beonux-recovery tests passed."

install:
	@install -Dm755 bin/beonux-recovery "$(DESTDIR)/usr/bin/beonux-recovery"
	@install -Dm755 scripts/build-recovery-uki.sh "$(DESTDIR)/usr/libexec/beonux-recovery/build-recovery-uki.sh"
	@install -Dm644 mkinitcpio/beonux-recovery.conf "$(DESTDIR)/etc/mkinitcpio.d/beonux-recovery.conf"
	@install -Dm644 mkinitcpio/hooks/beonux-recovery "$(DESTDIR)/usr/lib/initcpio/hooks/beonux-recovery"
	@install -Dm644 mkinitcpio/install/beonux-recovery "$(DESTDIR)/usr/lib/initcpio/install/beonux-recovery"
	@install -Dm644 pacman/90-beonux-recovery.hook "$(DESTDIR)/usr/share/libalpm/hooks/90-beonux-recovery.hook"
	@install -Dm644 efi/beonux-recovery.conf "$(DESTDIR)/usr/share/beonux-recovery/loader-entry.conf"

verify-install:
	@stage="$$(mktemp -d)" && trap 'rm -rf "$$stage"' EXIT && \
		$(MAKE) install DESTDIR="$$stage" >/dev/null && \
		test -x "$$stage/usr/bin/beonux-recovery" && \
		test -x "$$stage/usr/libexec/beonux-recovery/build-recovery-uki.sh" && \
		test -f "$$stage/etc/mkinitcpio.d/beonux-recovery.conf" && \
		test -f "$$stage/usr/lib/initcpio/hooks/beonux-recovery" && \
		test -f "$$stage/usr/lib/initcpio/install/beonux-recovery" && \
		test -f "$$stage/usr/share/libalpm/hooks/90-beonux-recovery.hook" && \
		test -f "$$stage/usr/share/beonux-recovery/loader-entry.conf" && \
		echo "[verify-install] Staged FHS install and permissions verified."

.PHONY: bench
bench:
	@bash scripts/bench.sh

.PHONY: coverage
coverage:
	@python3 scripts/coverage.py

.PHONY: telemetry
telemetry:
	@python3 scripts/observability.py

.PHONY: sbom
sbom:
	@python3 scripts/sbom.py --verify

# What is proved about the way back, checked by Lean. No gap and no assumption of our own.
.PHONY: lean
lean:
	@! grep -rnwE "sorry|admit|axiom|native_decide" proofs --include="*.lean" --exclude-dir=.lake
	@PATH="$$HOME/.elan/bin:$$PATH" bash -c "cd proofs && lake build"
