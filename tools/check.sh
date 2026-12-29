#!/bin/sh
set -u

unset PROJECT AGENT SKILLS_DIR CODEX_HOME MAKEFLAGS MFLAGS MAKELEVEL

SELF=$(cd "$(dirname "$0")" && pwd)/$(basename "$0")
SRC=$(cd "$(dirname "$0")/.." && pwd)
SKILL=skills/clarify
FILTER=${CASE:-}

run_shards() {
	jobs=${JOBS:-$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 4)}
	OUT=$(mktemp -d "${TMPDIR:-/tmp}/clarify-check.XXXXXX") || exit 1
	trap 'rm -rf "$OUT"' EXIT
	i=0
	while [ "$i" -lt "$jobs" ]; do
		SHARD=$i SHARDS=$jobs sh "$SELF" >"$OUT/$i" 2>&1 &
		i=$((i + 1))
	done
	wait
	cat "$OUT"/* | grep -v -e '^ok ' -e '^shard '
	[ -z "${V:-}" ] || cat "$OUT"/* | grep '^ok '
	passed=$(cat "$OUT"/* | grep -c '^ok ')
	failed=$(cat "$OUT"/* | grep -c '^FAIL ')
	selected=$(sed -n 's/^shard finished, selected //p' "$OUT"/* | sort -u)
	case $selected in
	'' | *[!0-9]*) echo "INCOMPLETE a shard did not finish; its output is above"; exit 1 ;;
	esac
	if [ "$(grep -l '^shard finished' "$OUT"/* | wc -l)" -ne "$jobs" ] || [ $((passed + failed)) -ne "$selected" ]; then
		echo "INCOMPLETE $selected cases selected, $((passed + failed)) reported"; exit 1
	fi
	[ "$selected" -gt 0 ] || { echo "no case name contains '$FILTER'"; exit 1; }
	echo "$passed passed, $failed failed, of $selected selected${FILTER:+ by '$FILTER'}  (V=1 lists them)"
	[ "$failed" -eq 0 ]
}

[ -n "${SHARD:-}" ] || { run_shards; exit; }

TMP=$(mktemp -d "${TMPDIR:-/tmp}/clarify-check.XXXXXX") || exit 1
trap 'rm -rf "$TMP"' EXIT
selected=0

NL=$(printf '\001')

mine() {
	case $1 in *"$FILTER"*) ;; *) return 1 ;; esac
	selected=$((selected + 1))
	[ $((selected % SHARDS)) -eq "$SHARD" ]
}

copy_to() {
	mkdir -p "$1/skills" &&
	cp -R "$SRC/Makefile" "$SRC/README.md" "$SRC/docs" "$SRC/eval" "$SRC/tools" "$1/" &&
	cp -R "$SRC/$SKILL" "$1/skills/" || exit 1
}

copy_() {
	d=$TMP/$(printf '%s' "$1" | tr -c 'a-zA-Z0-9' '_')
	copy_to "$d"
	printf '%s' "$d"
}

ok() { printf 'ok     %s\n' "$1"; }

not_ok() {
	printf 'FAIL   %s: %s\n' "$1" "$2"
	[ ! -s "$TMP/log" ] || sed 's/^/         /' "$TMP/log"
	printf "         rerun: make test CASE='%s'\n" "$1"
}

exited_as() {
	if [ "$1" = ok ]; then [ "$2" -eq 0 ]; else [ "$2" -ne 0 ]; fi
}

case_() {
	name=$1
	want=$2
	setup=$3
	where=${4:-indir}
	mine "$name" || return 0
	d=$(copy_ "$name")
	: >"$TMP/log"

	if [ -z "$STALE" ]; then
		mkdir -p "$d/$SKILL/reference" && printf '# Sample\n' >"$d/$SKILL/reference/sample.md" &&
		printf '\nSee `reference/sample.md`.\n' >>"$d/$SKILL/SKILL.md" || exit 1
	fi
	if [ -n "$setup" ] && ! ( cd "$d" && eval "$setup" ) >"$TMP/log" 2>&1; then
		not_ok "$name" 'the setup itself failed'; return
	fi
	[ -n "$STALE" ] || ( cd "$d" && make adopt ) >"$TMP/log" 2>&1 || { not_ok "$name" 'make adopt failed'; return; }
	if [ "$where" = foreign ]; then
		( cd / && make -f "$d/Makefile" check ) >"$TMP/log" 2>&1
	else
		( cd "$d" && make check ) >"$TMP/log" 2>&1
	fi
	got=$?
	if exited_as "$want" "$got"; then ok "$name"; else not_ok "$name" "want $want, make check exited $got"; fi
}

stale_() { STALE=1; case_ "$@"; STALE=; }
STALE=

# --- the tree is clean -------------------------------------------------------
stale_ 'clean tree'                      ok   ''
stale_ 'clean tree, foreign cwd via -f'  ok   '' foreign

# --- a cited reference does not resolve --------------------------------------
case_ 'missing ref, lower-case name'     fail 'printf "See \`nonexistent-file.md\`.\n" >> $SKILL/SKILL.md'
case_ 'missing ref, capitalised name'    fail 'printf "See \`NOTREAL.md\`.\n" >> $SKILL/reference/sample.md'
case_ 'missing ref, new root .md'        fail 'printf "See \`nonexistent-file.md\`.\n" > CONTRIBUTING.md'
case_ 'missing ref with a folder'        fail 'printf "See \`skills/clarify/reference/gone.md\`.\n" >> README.md'
case_ 'missing ref under eval/'          fail 'printf "See \`eval/nope.md\`.\n" >> README.md'
case_ 'missing ref spelled with ./'      fail 'printf "See \`./reference/gone.md\`.\n" >> $SKILL/SKILL.md'
case_ 'ref spelled with ./ that resolves' ok  'printf "See \`./reference/sample.md\`.\n" >> $SKILL/SKILL.md'
case_ 'skill cites a repo-only path'     fail 'printf "See \`eval/README.md\`.\n" >> $SKILL/SKILL.md'
case_ 'markdown link to a missing file'  fail 'printf "See [gone](reference/gone.md).\n" >> $SKILL/SKILL.md'
case_ 'link example in a code fence'     ok   'printf "\n\`\`\`markdown\nSee [the notes](NOTES.md).\n\`\`\`\n" >> README.md'
case_ 'longer fence holds a short one'   fail 'printf "\n\`\`\`\`markdown\nClose a fence with:\n\`\`\`\n\`\`\`\`\n\nSee [gone](gone.md).\n" >> README.md'
case_ 'link example in an indented fence' ok  'printf "\n   \`\`\`markdown\n   See [the notes](NOTES.md).\n   \`\`\`\n" >> README.md'
case_ 'CRLF fence still closes'          fail 'printf "\r\n\`\`\`sh\r\nx\r\n\`\`\`\r\n\r\nSee [g](gone.md).\r\n" >> README.md'
case_ 'link example in a ~~~ fence'      ok   'printf "\n~~~markdown\nSee [the notes](NOTES.md).\n~~~\n" >> README.md'
case_ 'link example in inline code'      ok   'printf "Use \`[x](notes.md)\` syntax.\n" >> README.md'
case_ 'markdown link that resolves'      ok   'printf "See [sample](reference/sample.md).\n" >> $SKILL/SKILL.md'
case_ 'missing link with an anchor'      fail 'printf "See [d](missing.md#section).\n" >> README.md'
case_ 'missing link in angle brackets'   fail 'printf "See [d](<missing.md>).\n" >> README.md'
case_ 'angle-bracket link that resolves' ok   'printf "See [sample](<reference/sample.md>).\n" >> $SKILL/SKILL.md'
case_ 'missing link with a title'        fail 'printf "See [d](gone.md \"Title\").\n" >> README.md'
case_ 'anchored link that resolves'      ok   'printf "See [sample](reference/sample.md#sample \"Rules\").\n" >> $SKILL/SKILL.md'
case_ 'missing ref, new .md in skill'    fail 'printf "See \`nonexistent-file.md\`.\n" > $SKILL/NOTES.md'
case_ 'reference dir deleted, foreign'   fail 'rm -rf $SKILL/reference' foreign
case_ 'cited file deleted, foreign'     fail 'rm $SKILL/reference/sample.md' foreign

# --- a reference file exists that SKILL.md never names ------------------------
case_ 'orphan file in reference/'        fail 'printf "# Orphan\n" > $SKILL/reference/orphan.md'
case_ 'orphan named by SKILL.md only'    ok   'printf "# Orphan\n" > $SKILL/reference/orphan.md
                                              printf "See \`reference/orphan.md\`.\n" >> $SKILL/SKILL.md'
case_ 'orphan non-.md file in reference/' fail 'printf "{}\n" > $SKILL/reference/example.json'
case_ 'non-.md file named by SKILL.md'   ok   'printf "{}\n" > $SKILL/reference/example.json
                                              printf "See \`reference/example.json\`.\n" >> $SKILL/SKILL.md'
case_ 'subdirectory under reference/'    fail 'mkdir $SKILL/reference/sub && printf "See \`gone.md\`.\n" > $SKILL/reference/sub/x.md'
case_ 'a dotfile in reference/ is not ours' ok 'printf "x\n" > $SKILL/reference/.DS_Store'

# --- something points at a parent --------------------------------------------
case_ 'parent ref in SKILL.md'           fail 'printf "See \`../escape.md\`.\n" >> $SKILL/SKILL.md'
case_ 'parent ref in README.md'          fail 'printf "See \`../escape.md\`.\n" >> README.md'
case_ 'parent ref in new root .md'       fail 'printf "See \`../escape.md\`.\n" > CONTRIBUTING.md'
case_ 'parent ref in a markdown link'    fail 'printf "See [x](../escape.md).\n" >> README.md'
case_ 'a URL may contain ../'            ok   'printf "See [ext](https://example.com/a/../b) and \`https://example.com/c/../d\`.\n" >> README.md'
case_ 'cd ../ outside any code span'     ok   'printf "Run \`make link\`, then cd ../ and repeat.\n" >> README.md'

# --- a relative path in an install example is not a parent reference ----------
case_ 'relative PROJECT= in a fence'     ok   'printf "\n\`\`\`sh\nmake link PROJECT=../sibling-repo\n\`\`\`\n" >> README.md'

# --- the page's copy, the evaluated text and the frontmatter ------------------
stale_ 'SKILL.md edited, not evaluated'  fail 'printf "One more rule.\n" >> $SKILL/SKILL.md'
stale_ 'description edited, not evaluated' fail 'sed "s/^description: \"/description: \"X/" $SKILL/SKILL.md > _ && mv _ $SKILL/SKILL.md'
stale_ 'pin deleted'                     fail 'rm eval/rollout/adopted.sha256'
stale_ 'edited, then make adopt'         ok   'printf "Use <x> & y.\n" >> $SKILL/SKILL.md && make adopt && grep -q "Use &lt;x&gt; &amp; y." docs/index.html'
stale_ 'page copy drifts'                fail 'sed "s/ask only what nothing readable answers/ask freely/" docs/index.html > _ && mv _ docs/index.html'
stale_ 'page loses its copy'             fail 'sed "s/<pre id=.skill.>/<pre>/" docs/index.html > _ && mv _ docs/index.html'
stale_ 'no page at all'                  ok   'rm docs/index.html'
case_ 'frontmatter name quoted'          ok   'sed "s/^name: clarify$/name: \"clarify\"/" $SKILL/SKILL.md > _ && mv _ $SKILL/SKILL.md'
case_ 'frontmatter name drifts'          fail 'sed "s/^name: clarify/name: clarify-v2/" $SKILL/SKILL.md > _ && mv _ $SKILL/SKILL.md'

# --- make link ----------------------------------------------------------------
link_case_() {
	name="link: $1"
	want=$2
	margs=$3
	assert=$4
	setup=${5:-}
	mine "$name" || return 0
	d=$(copy_ "$name")
	H=$d/home
	mkdir -p "$H/.claude" "$H/.codex" || exit 1
	S=$(cd "$d/$SKILL" && pwd -P)
	: >"$TMP/log"

	if [ -n "$setup" ] && ! ( cd "$d" && H=$H S=$S eval "$setup" ) >"$TMP/log" 2>&1; then
		not_ok "$name" 'the setup itself failed'; return
	fi
	( cd "$d" && make HOME="$H" CODEX_HOME="$H/.codex" $margs ) >"$TMP/log" 2>&1
	got=$?
	if ! exited_as "$want" "$got"; then
		not_ok "$name" "want $want, make $margs exited $got"
	elif ( cd "$d" && H=$H S=$S eval "$assert" ); then
		ok "$name"
	else
		not_ok "$name" "make $margs exited $got as expected, but the tree it left is wrong"
	fi
}

link_case_ 'installed CLIs get a link'   ok   'link' \
	'[ "$(readlink "$H/.claude/skills/clarify")" = "$S" ] &&
	 [ "$(readlink "$H/.codex/skills/clarify")" = "$S" ]'
link_case_ 'an absent CLI is skipped'    ok   'link' \
	'[ ! -e "$H/.gemini" ]'
link_case_ 'agy installed, agy linked'   ok   'link' \
	'[ "$(readlink "$H/.gemini/antigravity-cli/skills/clarify")" = "$S" ]' \
	'mkdir -p "$H/.gemini/antigravity-cli"'
link_case_ 'no CLI installed at all'     fail 'link' \
	'[ ! -e "$H/.claude/skills" ]' \
	'rm -rf "$H/.claude" "$H/.codex"'
link_case_ 'linking twice is idempotent' ok   'link' \
	'[ "$(readlink "$H/.claude/skills/clarify")" = "$S" ]' \
	'make HOME="$H" CODEX_HOME="$H/.codex" link >/dev/null 2>&1'
link_case_ 'a foreign link is refused'   fail 'link' \
	'[ "$(readlink "$H/.codex/skills/clarify")" = /elsewhere ]' \
	'mkdir -p "$H/.codex/skills" && ln -s /elsewhere "$H/.codex/skills/clarify"'
link_case_ 'a real directory is refused' fail 'link' \
	'[ -f "$H/.codex/skills/clarify/keep-me" ]' \
	'mkdir -p "$H/.codex/skills/clarify" && : > "$H/.codex/skills/clarify/keep-me"'
link_case_ 'AGENT= links only that one'  ok   'link AGENT=codex' \
	'[ -L "$H/.codex/skills/clarify" ] && [ ! -e "$H/.claude/skills/clarify" ]'
link_case_ 'an unknown AGENT stops'      fail 'link AGENT=nope' \
	'[ ! -e "$H/.claude/skills/clarify" ]'
link_case_ 'PROJECT= links the repo'     ok   'link PROJECT=proj' \
	'[ "$(readlink proj/.claude/skills/clarify)" = "$S" ] &&
	 [ "$(readlink proj/.agents/skills/clarify)" = "$S" ] &&
	 [ ! -e "$H/.claude/skills/clarify" ]' \
	'mkdir -p proj'
link_case_ 'SKILLS_DIR= overrides all'   ok   'link SKILLS_DIR=elsewhere/skills' \
	'[ "$(readlink elsewhere/skills/clarify)" = "$S" ] &&
	 [ ! -e "$H/.claude/skills/clarify" ]'
link_case_ 'our link, another spelling'  ok   'link' \
	'[ "$(readlink "$H/.codex/skills/clarify")" = "$d/alias/$SKILL" ]' \
	'ln -s "$d" "$d/alias" && mkdir -p "$H/.codex/skills" && ln -s "$d/alias/$SKILL" "$H/.codex/skills/clarify"'
link_case_ 'unlink takes that spelling'  ok   'unlink' \
	'[ ! -e "$H/.codex/skills/clarify" ] && [ ! -L "$H/.codex/skills/clarify" ]' \
	'ln -s "$d" "$d/alias" && mkdir -p "$H/.codex/skills" && ln -s "$d/alias/$SKILL" "$H/.codex/skills/clarify"'
link_case_ 'a dangling link is refused'  fail 'link' \
	'[ -L "$H/.codex/skills/clarify" ]' \
	'mkdir -p "$H/.codex/skills" && ln -s "$d/gone" "$H/.codex/skills/clarify"'
link_case_ 'SKILLS_DIR=~ is expanded'    ok   'link SKILLS_DIR=~' \
	'[ "$(readlink "$H/clarify")" = "$S" ] && [ ! -e "./~" ]'
link_case_ 'unlink removes only ours'    ok   'unlink' \
	'[ ! -e "$H/.claude/skills/clarify" ] &&
	 [ "$(readlink "$H/.gemini/antigravity-cli/skills/clarify")" = /elsewhere ]' \
	'make HOME="$H" CODEX_HOME="$H/.codex" link >/dev/null 2>&1
	 mkdir -p "$H/.gemini/antigravity-cli/skills" && ln -s /elsewhere "$H/.gemini/antigravity-cli/skills/clarify"'

# --- paths make cannot carry ----------------------------------------------------
refused_without_links() {
	name=$1
	root=$2
	shift 2
	if ( cd "$d" && make "$@" link ) >"$TMP/log" 2>&1; then
		not_ok "$name" 'make link exited 0'
	elif [ -n "$(find "$root" -type l)" ]; then
		not_ok "$name" "refused, but left $(find "$root" -type l)"
	else
		ok "$name"
	fi
}

for var in PROJECT SKILLS_DIR; do
	name="link: $var with a space refused"
	mine "$name" || continue
	d=$(copy_ "$name")
	mkdir -p "$d/home/.claude" "$d/home/my" "$d/home/my proj"
	refused_without_links "$name" "$d/home" HOME="$d/home" "$var=$d/home/my proj"
done

name='link: SKILLS_DIR=~/… under a spaced HOME refused'
if mine "$name"; then
	d=$(copy_ "$name")
	mkdir -p "$d/homes/h sp" "$d/homes/h"
	refused_without_links "$name" "$d/homes" HOME="$d/homes/h sp" SKILLS_DIR='~/skills'
fi

name='link: a spaced HOME is fine under PROJECT='
if mine "$name"; then
	d=$(copy_ "$name")
	mkdir -p "$d/h sp" "$d/proj"
	( cd "$d" && make HOME="$d/h sp" PROJECT="$d/proj" link ) >"$TMP/log" 2>&1
	if [ -L "$d/proj/.claude/skills/clarify" ]; then ok "$name"; else not_ok "$name" 'no link in the project'; fi
fi

name='a spaced repo path via -f is explained'
if mine "$name"; then
	copy_to "$TMP/sp ace"
	( cd / && make -f "$TMP/sp ace/Makefile" check ) >"$TMP/log" 2>&1
	if grep -q 'contains whitespace' "$TMP/log"; then ok "$name"; else not_ok "$name" 'the message does not say why'; fi
fi

name='a spaced repo path from inside still checks'
if mine "$name"; then
	copy_to "$TMP/in side"
	if ( cd "$TMP/in side" && make check ) >"$TMP/log" 2>&1; then ok "$name"; else not_ok "$name" 'make check failed'; fi
fi

name='a repo path with [ ] via -f still checks'
if mine "$name"; then
	copy_to "$TMP/glob[1]"
	if ( cd / && make -f "$TMP/glob[1]/Makefile" check ) >"$TMP/log" 2>&1; then ok "$name"; else not_ok "$name" 'make check failed'; fi
fi

echo "shard finished, selected $selected"
