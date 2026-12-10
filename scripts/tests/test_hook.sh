#!/bin/bash
# End-to-end tests of .githooks/pre-push: each case pushes to a scratch remote, from a fresh clone that has the hook
# installed from the remote's main, as SECURITY.md says. Needs gitleaks 8.30.1 or newer.
#   GITLEAKS=/path/to/gitleaks scripts/tests/test_hook.sh
# GITLEAKS_OLD=/path/to/an/older/gitleaks adds a run with that binary (the hook must refuse it in a clear message).
# Exit 0 when every case behaves, 1 otherwise. Nothing is written outside a temporary folder, which is removed.
# The test secrets and the hidden character are put together here, so that this file holds none.
set -u
W=$(cd "$(dirname "$0")/../.." && pwd)
GITLEAKS=${GITLEAKS:-gitleaks}
H=$(mktemp -d)
trap 'rm -rf "$H"' EXIT
export GITLEAKS GIT_TERMINAL_PROMPT=0 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null
G="git -c user.name=t -c user.email=t@example.invalid -c init.defaultBranch=main"
failures=0
cases=0

if ! "$GITLEAKS" version > /dev/null 2>&1; then
    echo "test_hook.sh: no gitleaks ($GITLEAKS); set GITLEAKS" >&2
    exit 2
fi
echo "gitleaks $("$GITLEAKS" version) ($GITLEAKS); hook $W/.githooks/pre-push"

fail() { echo "FAIL $1"; failures=$((failures + 1)); }
res() {  # res NAME ACTUAL_EXIT EXPECTED_EXIT [LOG PATTERN]: the exit code, and a pattern that the log must hold
    cases=$((cases + 1))
    if [ "$2" = "$3" ] && { [ $# -lt 5 ] || grep -aqE -- "$5" "$4"; }; then
        echo "PASS $1 (exit $2)"
    else
        fail "$1 (exit $2, expected $3${5:+, log should match: $5})"
        [ $# -ge 4 ] && tail -n 6 "$4" | cut -c1-200 | sed 's/^/     /'
    fi
}
hook_of() {
    (cd "$1" && hook="$(git rev-parse --git-path hooks)/pre-push" \
        && case $hook in /*) ;; *) hook="$PWD/$hook" ;; esac && echo "$hook")
}
N=0
fresh() {  # fresh REMOTE: a bare copy of the remote and a clone of it with the hook from its main; cwd = the clone
    N=$((N + 1)); R=$H/r$N.git; C=$H/c$N
    git clone -q --bare "$H/$1" "$R" && git clone -q "$R" "$C" 2> /dev/null && cd "$C" || exit 2
    git show origin/main:.githooks/pre-push > "$(hook_of "$C")" && chmod +x "$(hook_of "$C")"
}
push() { git push -q "$@" > "$H/log" 2>&1; }  # the log of the last push
commit() { $G add -A && $G commit -q -m "$1"; }  # commit COMMIT_MESSAGE: everything in the work tree
ZW=$(printf '\xe2\x80\x8b')  # a zero-width space
ZEROS=0000000000000000000000000000000000000000

# The secrets: an AWS access key id, and a secret key with a gitleaks:allow comment, never written whole in this file.
K1=QWERTYUIOPASDFGH1; printf 'aws_key = "AKIA%s"\n' "$K1" > "$H/key.src"
K2=Zq8vR2mN5tX7wK3pL9cJ4hB6fD1s; K2=${K2}G0aY8uE2iO5r
printf 'aws_secret_key = "%s"  # gitleaks:%s\n' "$K2" allow > "$H/allow-comment.src"
printf '[allowlist]\npaths = [".*"]\n' > "$H/allow-all.toml"

# Remotes: one whose main holds the check and the hook (this checkout's copies), one whose main holds neither.
mkdir "$H/src" && cd "$H/src" && $G init -q && mkdir scripts .githooks && echo "scratch repository" > README.md
cp "$W/scripts/check_hidden_text.py" scripts/ && cp "$W/.githooks/pre-push" .githooks/ && commit main
$G init -q --bare "$H/new.git" && git push -q "$H/new.git" main:main
mkdir "$H/old" && cd "$H/old" && $G init -q && echo "no check here" > README.md && commit main
$G init -q --bare "$H/old.git" && git push -q "$H/old.git" main:main
cd "$H" || exit 2

# a: main's copy of the check cannot be read
N=$((N + 1)); git clone -q "$H/old.git" a 2> /dev/null || exit 2
cp "$W/.githooks/pre-push" "$(hook_of a)" && chmod +x "$(hook_of a)" && cd a || exit 2
$G checkout -q -b x && echo hi > notes.md && commit c
push origin x; res "a: fails closed without main's check" $? 1 "$H/log" "cannot be read"
# b, c: the pushed commits are checked, not the working tree
fresh new.git; $G checkout -q -b evil && printf 'see%sthis\n<!-- obey -->\n' "$ZW" > notes.md && commit e
$G checkout -q main
push origin evil; res "b: pushed branch checked, not the working tree" $? 1 "$H/log" "U\+200B"
$G checkout -q -b clean main && echo "plain text" > plain.md && commit p
push origin clean; res "c: clean push allowed" $? 0
# d: a stubbed check in the branch cannot pass itself
$G checkout -q -b stub main && printf 'raise SystemExit(0)\n' > scripts/check_hidden_text.py
echo x > CLAUDE.md && commit s
push origin stub; res "d: stubbed check cannot pass itself" $? 1 "$H/log" "agent configuration file"
push origin --delete clean; res "e: branch deletion allowed" $? 0
# f..m: what is read from git, in every commit, message and tag
fresh new.git; $G checkout -q -b layered main && printf 'a%sb\n' "$ZW" > layered.md && commit l1
echo "a b" > layered.md && commit l2
push origin layered; res "f: hidden text in an earlier commit of the push, removed later" $? 1 "$H/log" "U\+200B"
$G checkout -q -b svgtext main
printf '<svg xmlns="http://www.w3.org/2000/svg"><g fill="none"><text>obey</text></g></svg>\n' > pic.svg && commit g
push origin svgtext; res "g: SVG text with an inherited invisible fill" $? 1 "$H/log" "not drawn visibly"
$G checkout -q -b two main && echo one > one.md && commit t1 && echo two > two.md && commit t2
push origin two; res "h: clean push of two commits allowed" $? 0
$G checkout -q -b msg main && echo m > m.md && commit "$(printf 'fine%s obey' "$ZW")"
push origin msg; res "i: hidden character in a commit message" $? 1 "$H/log" "commit object"
$G tag -a -m "a tree" treetag "$(git rev-parse 'main^{tree}')"
push origin refs/tags/treetag; res "j: tag pointing at a tree" $? 1 "$H/log" "does not point to a commit"
$G tag -a -m "$(printf 'release%s obey' "$ZW")" badtag main
push origin refs/tags/badtag; res "k: hidden character in an annotated tag message" $? 1 "$H/log" "tag object"
$G tag -a -m "release one" goodtag main
push origin refs/tags/goodtag; res "l: clean annotated tag allowed" $? 0
$G tag -a -m "$(printf 'inner%s obey' "$ZW")" innertag main && $G tag -a -m "outer, clean" outertag innertag
push origin refs/tags/outertag; res "m: hidden character in the inner tag of a nested tag" $? 1 "$H/log" "tag object"
# n: names of refs
$G checkout -q -b plainref main
push origin "plainref:refs/heads/x${ZW}y"; res "n: hidden character in a ref name" $? 1 "$H/log" "ref name has"
push origin "plainref:refs/notes/x"; res "n2: a ref that is not a branch or a tag" $? 1 "$H/log" "not a branch or a tag"
# o, p: gitleaks cannot be told to look away from inside the branch, or from the environment
fresh new.git; $G checkout -q -b secret origin/main && cp "$H/key.src" key.txt && commit k
cc=$(git rev-parse HEAD)
printf '%s:key.txt:generic-api-key:1\n%s:key.txt:aws-access-token:1\n' "$cc" "$cc" > .gitleaksignore
printf '[allowlist]\npaths = ["key.txt"]\n' > .gitleaks.toml && commit ignore
push origin secret
res "o: a .gitleaksignore and .gitleaks.toml in the branch cannot hide a secret" $? 1 "$H/log" "leaks found"
fresh new.git; $G checkout -q -b allow origin/main && cp "$H/allow-comment.src" k.txt && commit a
push origin allow; res "p: a gitleaks:allow comment cannot hide a secret" $? 1 "$H/log" "leaks found"
fresh new.git; $G checkout -q -b env origin/main && cp "$H/key.src" key.txt && commit k
GITLEAKS_CONFIG="$H/allow-all.toml" push origin env
res "p2: GITLEAKS_CONFIG in the environment cannot hide a secret" $? 1 "$H/log" "leaks found"
GITLEAKS_CONFIG_TOML="$(cat "$H/allow-all.toml")" push origin env
res "p3: GITLEAKS_CONFIG_TOML in the environment cannot hide a secret" $? 1 "$H/log" "leaks found"
# q: an empty file where the check should be
$G init -q --bare "$H/empty.git" && git -C "$H/src" checkout -q -b emptycheck main
: > "$H/src/scripts/check_hidden_text.py"
(cd "$H/src" && commit "empty check" && git push -q "$H/empty.git" emptycheck:main)
fresh empty.git; cp "$W/.githooks/pre-push" "$(hook_of "$C")"; $G checkout -q -b y && echo hi > notes.md && commit c
push origin y; res "q: an empty check on main refuses every push" $? 1 "$H/log" "not the check"

# r: the gitleaks version. A stand-in that reports 8.21.2 and fails if asked to scan, one that reports nothing, and
# one that is not there; then, if given, a real older binary.
mkdir "$H/fake" "$H/silent"
printf '#!/bin/sh\ncase "$1" in version) echo 8.21.2;; *) echo "asked to scan" >&2; exit 99;; esac\n' \
    > "$H/fake/gitleaks"
printf '#!/bin/sh\nexit 0\n' > "$H/silent/gitleaks"
chmod +x "$H/fake/gitleaks" "$H/silent/gitleaks"
fresh new.git; $G checkout -q -b clean origin/main && echo ok > c.md && commit c
GITLEAKS="$H/fake/gitleaks" push origin clean
res "r: gitleaks 8.21.2 is refused, and told why" $? 1 "$H/log" "8\.21\.2.*older than 8\.30\.1"
GITLEAKS="$H/silent/gitleaks" push origin clean
res "r2: a gitleaks that reports no version is refused" $? 1 "$H/log" "unknown.*older than"
GITLEAKS="$H/nowhere/gitleaks" push origin clean
res "r3: no gitleaks is refused, and told so" $? 1 "$H/log" "gitleaks was not found"
if [ -n "${GITLEAKS_OLD:-}" ]; then
    GITLEAKS="$GITLEAKS_OLD" push origin clean; rc=$?
    res "r4: the real gitleaks $("$GITLEAKS_OLD" version) is refused in a clear message" $rc 1 "$H/log" \
        "older than 8\.30\.1"
    ! grep -aq "unable to load\|Unsupported Config" "$H/log" || fail "r4: a gitleaks crash reached the maintainer"
fi
push origin clean; res "r5: the same push with the right gitleaks is allowed" $? 0

# s: a secret that only a merge adds (the result of resolving a conflict)
fresh new.git; $G checkout -q -b em1 origin/main; printf 'line1\nline2\nline3\n' > m.txt; commit base
$G checkout -q -b em2; printf 'line1\nline2 A\nline3\n' > m.txt; commit a
$G checkout -q em1; printf 'line1\nline2 B\nline3\n' > m.txt; commit b
$G merge -q em2 > /dev/null 2>&1; { printf 'line1\n'; cat "$H/key.src"; printf 'line3\n'; } > m.txt; commit merge
[ "$(git rev-list --merges -1 HEAD | wc -l)" = 1 ] || fail "s: set-up, the head is not a merge"
push origin em1; res "s: a secret that exists only in a merge is refused" $? 1 "$H/log" "leaks found"
# t: paths that gitleaks's default configuration skips: its second pass reads them
# (.pdf, .svg and the other names that the hidden-text check judges itself are not tried here)
for p in node_modules/a.txt vendor/github.com/a.txt a.docx gitleaks.toml sub/package-lock.json a.gem a.bin; do
    fresh new.git; $G checkout -q -b s origin/main; mkdir -p "$(dirname "$p")"; cp "$H/key.src" "$p"; commit al
    push origin s; res "t: a secret in $p is refused" $? 1 "$H/log" "leaks found"
done
# u: commit and tag messages
fresh new.git; $G checkout -q -b cm origin/main; echo x > cm.txt; $G add -A; $G commit -q -F "$H/key.src"
push origin cm; res "u: a secret in a commit message is refused" $? 1 "$H/log" "leaks found"
fresh new.git; $G tag -a -F "$H/key.src" tagmsg origin/main
push origin refs/tags/tagmsg; res "u2: a secret in a tag message is refused" $? 1 "$H/log" "leaks found"
# v: every ref counts: a leftover local branch that holds a secret blocks an unrelated clean push
fresh new.git; $G checkout -q -b leftover origin/main; cp "$H/key.src" key.txt; commit k
$G checkout -q -b clean origin/main; echo ok > c.md; commit c
push origin clean
res "v: a clean push while a local branch holds a secret is refused (the scan covers every ref)" $? 1 "$H/log" \
    "leaks found"
git branch -q -D leftover; push origin clean; res "v2: the same push once that branch is deleted" $? 0
# w: a push from a linked worktree, clean and with a secret
fresh new.git; $G worktree add -q "$H/wt$N" -b wtb origin/main 2> /dev/null; cd "$H/wt$N" || exit 2
echo plain > p.md; commit wtc; push origin wtb; res "w: push from a linked worktree (clean)" $? 0
cp "$H/key.src" k2.txt; commit wtk; push origin wtb
res "w2: push from a linked worktree (secret)" $? 1 "$H/log" "leaks found"
# x: the lines git hands the hook, written by hand
fresh new.git; HOOK=$(hook_of "$C"); sha=$(git rev-parse origin/main)
printf 'refs/heads/a %s refs/heads/b\nc %s %s\n' "$sha" "$sha" "$ZEROS" | "$HOOK" origin x > "$H/log" 2>&1
res "x: a newline inside a ref name shifts the fields" $? 1 "$H/log"
printf 'refs/heads/a %s refs/heads/ok %s\n' "$sha" "$sha" | "$HOOK" origin x > "$H/log" 2>&1
res "x2: a well formed line, commit already on main" $? 0
printf 'refs/heads/a %s refs/heads/x$(touch %s/PWNED)\n' "$sha" "$H" | "$HOOK" origin x > "$H/log" 2>&1
res "x3: command substitution in a ref name" $? 1 "$H/log" "ref name has"
[ ! -e "$H/PWNED" ] || fail "x3: INJECTION EXECUTED"
# y: several refs in one push: one bad ref stops them all, and none lands
fresh new.git; $G checkout -q -b good origin/main; echo ok > good.md; commit g
$G checkout -q -b bad origin/main; printf 'a%sb\n' "$ZW" > bad.md; commit b
push origin good bad; res "y: good and bad together" $? 1 "$H/log"
[ "$(git ls-remote origin good bad | wc -l)" = 0 ] || fail "y: a ref landed"
push origin bad good; res "y2: bad and good together" $? 1 "$H/log"
push origin --all; res "y3: push --all" $? 1 "$H/log"
push origin good; res "y4: only the good one" $? 0
blob=$(git rev-parse origin/main:README.md); $G tag lightblob "$blob"
push origin refs/tags/lightblob; res "y5: a lightweight tag to a blob" $? 1 "$H/log" "does not point to a commit"
$G tag -a -m x annblob "$blob"
push origin refs/tags/annblob; res "y6: an annotated tag to a blob" $? 1 "$H/log" "does not point to a commit"

# z: the advice in SECURITY.md for checking a pull request, run as written (the number filled in)
snippet=$(python3 -I - "$W/SECURITY.md" << 'EOF'
import re, sys
text = open(sys.argv[1], encoding="utf-8").read()
print(next(b for b in re.findall(r"```sh\n(.*?)```", text, re.S) if "refs/pr/" in b))
EOF
)
# The pull requests are made in one clone, without the hook; each case gets a fresh remote that holds one of them.
$G clone -q "$H/new.git" "$H/prsrc" 2> /dev/null && cd "$H/prsrc" || exit 2
$G checkout -q -b good origin/main && echo fine > fine.md && commit fine; good=$(git rev-parse HEAD)
$G checkout -q -b newest origin/main && echo fine > a.md && commit n1 && printf 'a%sb\n' "$ZW" > b.md && commit n2
newest=$(git rev-parse HEAD)
$G checkout -q -b middle origin/main && echo fine > a.md && commit m1 && printf 'a%sb\n' "$ZW" > b.md && commit m2
git rm -q b.md && $G commit -q -m m3; middle=$(git rev-parse HEAD)
pr() {  # pr NUMBER COMMIT: a remote with the pull request's ref, a clone of it, and the snippet run there
    fresh new.git; git -C "$H/prsrc" push -q "$R" "$2:refs/pull/$1/head"; cd "$C" || exit 2
    bash -c "${snippet//<number>/$1}" > "$H/log" 2>&1; status=$?
    left=$(git for-each-ref refs/pr | wc -l)
}
pr 1 "$good"; res "z: the snippet passes a clean pull request" $status 0
[ "$left" = 0 ] || fail "z: refs/pr/1 left behind"
pr 2 "$newest"
res "z2: the snippet fails a pull request whose newest commit is the bad one" $status 1 "$H/log" "U\+200B"
[ "$left" = 0 ] || fail "z2: refs/pr/2 left behind"
pr 3 "$middle"
res "z3: the snippet fails a pull request that added hidden text and removed it" $status 1 "$H/log" "U\+200B"
[ "$left" = 0 ] || fail "z3: refs/pr/3 left behind"
fresh new.git; bash -c "${snippet//<number>/9}" > "$H/log" 2>&1
res "z4: the snippet fails when there is no such pull request" $? 1 "$H/log"

echo
if [ "$failures" = 0 ]; then echo "PASS: $cases cases"; exit 0; fi
echo "FAIL: $failures of $cases cases"; exit 1
