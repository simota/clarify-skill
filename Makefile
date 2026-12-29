NAME    := clarify
$(if $(realpath $(lastword $(MAKEFILE_LIST))),,$(error the path to this Makefile contains whitespace; run make from inside the repository instead))
REPO    := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
SKILL   := $(REPO)/skills/$(NAME)
PROJECT ?=
AGENT   ?= claude codex agy
PAGES    := $(REPO)/docs
PAGES_PORT ?= 8000

CODEX_HOME ?= $(HOME)/.codex

tilde     = $(abspath $(patsubst ~,$(HOME),$(patsubst ~/%,$(HOME)/%,$(1))))

PROJECTD := $(call tilde,$(PROJECT))
SKILLSD  := $(call tilde,$(SKILLS_DIR))

ifneq ($(filter link unlink status,$(MAKECMDGOALS)),)
$(foreach v,$(if $(strip $(SKILLS_DIR)),SKILLSD,$(if $(strip $(PROJECT)),PROJECTD,HOME CODEX_HOME)),$(if $(word 2,$($(v))),$(error $(if $(filter SKILLSD,$(v)),SKILLS_DIR (as expanded),$(if $(filter PROJECTD,$(v)),PROJECT (as expanded),$(v))) contains whitespace, which make cannot carry — use a path without spaces)))
endif

ifeq ($(strip $(PROJECT)),)
tgt_claude := $(HOME)/.claude|$(HOME)/.claude/skills
tgt_codex  := $(CODEX_HOME)|$(CODEX_HOME)/skills
tgt_agy    := $(HOME)/.gemini/antigravity-cli|$(HOME)/.gemini/antigravity-cli/skills
else
tgt_claude := $(PROJECTD)|$(PROJECTD)/.claude/skills
tgt_codex  := $(PROJECTD)|$(PROJECTD)/.agents/skills
tgt_agy    := $(PROJECTD)|$(PROJECTD)/.agents/skills
endif

UNKNOWN := $(filter-out claude codex agy,$(AGENT))
ifneq ($(UNKNOWN),)
$(error unknown AGENT: $(UNKNOWN) — pick from: claude codex agy)
endif

ifeq ($(strip $(SKILLS_DIR)),)
TARGETS := $(sort $(foreach a,$(AGENT),$(tgt_$(a))))
else
TARGETS := /|$(SKILLSD)
endif

QTARGETS := $(foreach t,$(TARGETS),'$(t)')

OURS = [ -L "$$d" ] && [ "$$(cd "$$d" 2>/dev/null && pwd -P)" = "$$(cd "$(SKILL)" && pwd -P)" ]

.PHONY: help link unlink status check adopt test pages

help:
	@echo "make link      [AGENT=<a>] [PROJECT=<repo>] [SKILLS_DIR=<dir>]  symlink $(NAME) into each skills directory"
	@echo "make unlink    [AGENT=<a>] [PROJECT=<repo>] [SKILLS_DIR=<dir>]  remove the links this repo owns"
	@echo "make status    [AGENT=<a>] [PROJECT=<repo>] [SKILLS_DIR=<dir>]  report each destination"
	@echo "make check                                                      references resolve, SKILL.md is the evaluated text"
	@echo "make adopt                                                      after evaluating SKILL.md: pin its hash, refresh the page copy"
	@echo "make test                                                       run the fixture battery over make check and make link"
	@echo ""
	@echo "make pages                                                      preview the docs/ site (PAGES_PORT=$(PAGES_PORT))"
	@echo ""
	@echo "agents: $(AGENT)   (claude | codex | agy)"
	@echo "repo:   $(REPO)"
	@echo "skill:  $(SKILL)"
	@$(foreach t,$(TARGETS),echo "dest:   $(word 2,$(subst |, ,$(t)))/$(NAME)";)

link:
	@n=0; \
	for t in $(QTARGETS); do \
		guard=$${t%%|*}; dir=$${t##*|}; d="$$dir/$(NAME)"; \
		if [ ! -d "$$guard" ]; then echo "skip     $$d — $$guard does not exist"; continue; fi; \
		if [ -L "$$d" ]; then \
			if $(OURS); then echo "ok       $$d already linked"; n=$$((n+1)); continue; fi; \
			echo "refusing $$d is a symlink to $$(readlink "$$d") — resolve it, then re-run" >&2; exit 1; \
		elif [ -e "$$d" ]; then \
			echo "refusing $$d exists and is not a symlink — move it aside first" >&2; exit 1; \
		fi; \
		mkdir -p "$$dir" && ln -s "$(SKILL)" "$$d" || exit 1; \
		echo "linked   $$d -> $(SKILL)"; n=$$((n+1)); \
	done; \
	if [ $$n -eq 0 ]; then echo "nothing linked — no skills directory found for: $(AGENT)" >&2; exit 1; fi; \
	echo "invoke it with:  clarify   (or /clarify in a slash-command harness)"

unlink:
	@for t in $(QTARGETS); do \
		dir=$${t##*|}; d="$$dir/$(NAME)"; \
		if $(OURS); then rm "$$d"; echo "unlinked $$d"; \
		elif [ -L "$$d" ]; then echo "skip     $$d — links to $$(readlink "$$d"), not this skill"; \
		elif [ -e "$$d" ]; then echo "skip     $$d — not a symlink, leaving it alone"; \
		else echo "none     $$d"; fi; \
	done

status:
	@echo "skill    $(SKILL)"
	@for t in $(QTARGETS); do \
		dir=$${t##*|}; d="$$dir/$(NAME)"; \
		if [ -L "$$d" ]; then echo "link     $$d -> $$(readlink "$$d")"; \
		elif [ -e "$$d" ]; then echo "other    $$d exists and is not a symlink"; \
		else echo "none     $$d"; fi; \
	done

check:
	@python3 "$(REPO)/tools/skill_check.py"

adopt:
	@python3 "$(REPO)/tools/skill_check.py" --adopt

pages:
	@echo "serving $(PAGES) at http://localhost:$(PAGES_PORT)/ — ctrl-c to stop"
	@python3 -m http.server $(PAGES_PORT) --directory "$(PAGES)"

test:
	@sh "$(REPO)/tools/check.sh"
