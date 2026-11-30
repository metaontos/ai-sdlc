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
	@set -eu; tmp=$$(mktemp -d); \
	trap 'rm -rf "$$tmp"' EXIT; \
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

audit: ## Аудит трассируемости/метрик SDD: make audit REPO=/abs/path
	@test -n "$(REPO)" || { echo "Укажи REPO=/abs/path"; exit 1; }
	python3 template/tools/sdd_audit.py --repo "$(REPO)" --trace --metrics

drift: ## Дрейф управляемого контента против манифеста: make drift REPO=/abs/path ARGS="--manifest …"
	@test -n "$(REPO)" || { echo "Укажи REPO=/abs/path"; exit 1; }
	python3 template/tools/toolkit-drift.py --repo "$(REPO)" --strict $(ARGS)

debt: ## Ratchet структурного долга (oversized-файлы + метки): make debt REPO=/abs/path ARGS="--allow-missing-budget"
	@test -n "$(REPO)" || { echo "Укажи REPO=/abs/path"; exit 1; }
	python3 template/tools/debt-ratchet.py --repo "$(REPO)" --strict $(ARGS)

docs-lint: ## Линт канонической документации (ссылки и токены): make docs-lint REPO=/abs/path
	@test -n "$(REPO)" || { echo "Укажи REPO=/abs/path"; exit 1; }
	python3 template/tools/docs-lint.py --repo "$(REPO)" --strict

risk: ## Классификация риска изменений (маршрут ревью): make risk REPO=/abs/path
	@test -n "$(REPO)" || { echo "Укажи REPO=/abs/path"; exit 1; }
	python3 template/tools/review-risk.py --repo "$(REPO)" --strict

skills: ## Индекс скиллов и рекомендации (advisory): make skills REPO=/abs/path
	@test -n "$(REPO)" || { echo "Укажи REPO=/abs/path"; exit 1; }
	python3 template/tools/skill-index.py --repo "$(REPO)" --strict

context: ## Сборка контекста под scope: make context REPO=/abs/path SCOPE=standard ARGS="--execution src/x.py …"
	@test -n "$(REPO)" || { echo "Укажи REPO=/abs/path"; exit 1; }
	@test -n "$(SCOPE)" || { echo "Укажи SCOPE=trivial|small|standard|complex|debug|onboard"; exit 1; }
	python3 template/tools/context-pack.py --repo "$(REPO)" --scope "$(SCOPE)" $(ARGS)

lint: ## Проверить bootstrap.sh через shellcheck (если установлен)
	@if command -v shellcheck >/dev/null 2>&1; then \
		shellcheck bootstrap.sh && echo "OK: shellcheck"; \
	else \
		echo "shellcheck не установлен — пропуск"; \
	fi

test: ## Регрессионные тесты установщика и аудитора (stdlib, временные репозитории)
	PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v

.PHONY: help bootstrap dry-run verify audit drift debt docs-lint risk skills context lint test
