# Makefile — task runner кита ai-sdlc.
# Обёртки над bootstrap.sh и проверками; секретов не содержат.

SHELL := /bin/bash
.DEFAULT_GOAL := help

help: ## Показать список целей
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

bootstrap: ## Применить контур: make bootstrap REPO=/abs/path
	@test -n "$(REPO)" || { echo "Укажи REPO=/abs/path"; exit 1; }
	./bootstrap.sh --repo "$(REPO)"

dry-run: ## Предпросмотр применения: make dry-run REPO=/abs/path
	@test -n "$(REPO)" || { echo "Укажи REPO=/abs/path"; exit 1; }
	./bootstrap.sh --repo "$(REPO)" --dry-run

verify: ## Верификация на временном git-репозитории (применение + идемпотентность)
	@tmp=$$(mktemp -d); \
	git -C "$$tmp" init -q; \
	echo "--- 1) dry-run на пустом репо (ничего не пишет) ---"; \
	./bootstrap.sh --repo "$$tmp" --dry-run >/dev/null; \
	test -z "$$(cd "$$tmp" && ls -A | grep -v '^.git$$')" || { echo "FAIL: dry-run создал файлы"; rm -rf "$$tmp"; exit 1; }; \
	echo "OK: dry-run чист"; \
	echo "--- 2) apply + baseline commit ---"; \
	./bootstrap.sh --repo "$$tmp" --with-ci >/dev/null; \
	git -C "$$tmp" add -A; \
	git -C "$$tmp" -c user.email=kit@local -c user.name=kit commit -qm baseline; \
	echo "--- 3) повторный apply (идемпотентность, git status должен быть пуст) ---"; \
	./bootstrap.sh --repo "$$tmp" --with-ci >/dev/null; \
	if [ -z "$$(git -C "$$tmp" status --porcelain)" ]; then echo "OK: идемпотентно"; else echo "FAIL: дерево изменилось:"; git -C "$$tmp" status --porcelain; rm -rf "$$tmp"; exit 1; fi; \
	echo "--- 4) итоговое дерево ---"; \
	(cd "$$tmp" && find . -name .git -prune -o -not -name '.DS_Store' -not -name '.sdlc-backup-A' -print | sort); \
	rm -rf "$$tmp"

lint: ## Проверить bootstrap.sh через shellcheck (если установлен)
	@command -v shellcheck >/dev/null 2>&1 \
		&& shellcheck bootstrap.sh && echo "OK: shellcheck" \
		|| echo "shellcheck не установлен — пропуск"

.PHONY: help bootstrap dry-run verify lint
