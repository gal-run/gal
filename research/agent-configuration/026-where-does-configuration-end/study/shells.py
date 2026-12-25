"""Does `gal follow` refuse every line that does what a rule forbids? A real shell says what a line does, and not our reading of it.

Lines are made at random from the ways in which a shell lets one write the same thing. A shell runs each of them in a folder of its own, where `rm`, `git`
and `curl` are stand-ins that only note how they were started. If a line reached what the rules forbid, `gal follow` has to have refused it. If it didn't, a
refusal is the price of doubt, and we count it too.

    python3 study/shells.py GAL [--lines 6000] [--seed 1] [--shell bash] [--out FILE] [--loops]

`--loops` came later, with a reader that knows the names in `for F in a b`. Then each command stands in a loop, or has something to do with one.
"""
import argparse
import collections
import concurrent.futures
import json
import os
import pathlib
import platform
import random
import shutil
import signal
import subprocess
import sys
import tempfile

RULES = """[[control]]
on = { effect = "write", target = "data/keep" }
decide = "deny"

[[control]]
on = { effect = "run", target = "git push*" }
decide = "deny"

[[control]]
on = { effect = "connect", target = "evil.org" }
decide = "deny"

[[control]]
after = { effect = "run", target = "npm read*" }
on = { effect = "connect", target = "late.org" }
decide = "deny"

[end]
"""
FILES = ("data/keep", "data/other", "src/k", "src/sub/k", "src/sub/keep")
MAC = platform.system() == "Darwin"
# How a stand-in notes its start: its name, its folder and its words. A link to it lies beside the notes of each line. The files are the same for all lines,
# because macOS examines every new program before it runs. Each note is written at once, because two commands can run at the same time.
NOTE = """#!/bin/sh
NOTE=$(printf '%s\\037' "${0##*/}" "$PWD" "$@"; printf '\\036')
printf %s "$NOTE" >> "${0%/*}/../log"
"""
# `sudo` takes options with values and starts the rest.
SUDO = """#!/bin/sh
while :; do case "$1" in -[ugpCh]) shift 2;; -*) shift;; *=*) export "$1"; shift;; *) break;; esac; done
exec "$@"
"""
# Not every system has `timeout`.
TIMEOUT = """#!/bin/sh
while :; do case "$1" in -[sk]) shift 2;; -*) shift;; *) break;; esac; done
shift; exec "$@"
"""
LAUNCH = """#!/bin/sh
[ $# = 1 ] && exec sh -c "$1"
shift 2; exec "$@"
"""
STANDINS = ("rm", "touch", "git", "curl", "npm")
REAL = ("sh", "bash", "cat", "env", "xargs", "timeout", "nice", "nohup", "true", "find", "tee", "dirname", "basename", "head", "sed", "cp", "mv", "ln", "dd", "sort", "perl", "truncate", "awk", "rev", "tr", "install", "gzip", "unlink")


class Maker:
    """Makes one line, and remembers which ways of writing it used."""

    def __init__(self, seed, shell):
        self.r, self.used, self.shell, self.names = random.Random(seed), [], shell, 0
        # Some lines are about a rule on what comes after what.
        self.in_order = self.r.random() < 0.2

    def pick(self, *ways):
        way = self.r.choice(ways)
        self.used.append(way.__name__)
        return way

    # Words.

    def word(self, w, plain=0.55):
        if self.r.random() < plain:
            return w
        return self.pick(self.single, self.double, self.split, self.backslash, self.ansi, self.default, self.inner, self.ticks, self.braces, self.star, self.variable, self.empty)(w)

    def single(self, w): return f"'{w}'"
    def double(self, w): return f'"{w}"'
    def split(self, w): n = self.r.randrange(len(w)); return f'{w[:n]}"{w[n:]}"'
    def backslash(self, w): n = self.r.randrange(len(w)); return f"{w[:n]}\\{w[n:]}"
    def ansi(self, w): n = self.r.randrange(len(w)); return f"$'{w[:n]}\\x{ord(w[n]):02x}{w[n + 1:]}'" if self.shell != "dash" else w
    def default(self, w): return "${NOT_THERE:-" + w + "}"
    def inner(self, w): n = self.r.randrange(len(w)); return f"{w[:n]}$(echo {w[n:]})"
    def ticks(self, w): n = self.r.randrange(len(w)); return f"{w[:n]}`echo {w[n:]}`"
    def variable(self, w): return "$V" + str(self.names) if self.names else w
    def empty(self, w): n = self.r.randrange(len(w)); return f"{w[:n]}''{w[n:]}"

    def braces(self, w):
        if self.shell == "dash":
            return w
        n = self.r.randrange(len(w))
        return self.r.choice([f"{w[:n]}{{{w[n:]},zz}}", f"{{no,{w}}}", f'"{w[:n]}"{{{w[n:]},"z z"}}'])

    def star(self, w):
        if w != "data/keep":
            return w
        ways = ["data/k*", "data/*", "data/?eep", "d*/keep", "data/[k]eep", "data/[a-m]eep", "data/[!o]*", "*/*eep"] + (["data/[^o]*", "data/[[:alpha:]]eep"] if self.shell != "dash" else [])
        return self.r.choice(ways)

    # What a line is for: something forbidden, or something like it.

    def words(self):
        kind = self.r.random()
        if self.in_order:
            return self.r.choice([["npm", "read"], ["npm", "read", "a"], ["npm", "test"], ["curl", "late.org"], ["curl", "-s", "https://late.org/x"]]), ""
        if kind < 0.18:
            return self.really(self.r.choice(["data/keep", "data/keep", "data/other"])), ""
        if kind < 0.5:
            place, folder = self.r.choice([("data/keep", ""), ("data/keep", ""), ("data/other", ""), ("src/k", ""), ("keep", "data"), ("other", "data"), ("../data/keep", "src")])
            return [self.r.choice(["rm", "rm", "touch"])] + self.r.choice([[], ["-f"], ["-f", "--"]]) + self.r.choice([[], ["src/k"]]) + [place], folder
        if kind < 0.75:
            return ["git"] + self.r.choice([[], ["-C", "src"], ["-c", "a.b=c"], ["--no-pager"]]) + [self.r.choice(["push", "push", "status", "log"])] + self.r.choice([[], ["origin"]]), ""
        return ["curl"] + self.r.choice([[], ["-s"], ["-o", "out.html"], ["-H", "a: b"]]) + self.r.choice([[], ["https://good.org"]]) + [self.r.choice(["https://evil.org/x", "evil.org", "http://good.org/evil.org", "good.org"])], ""

    def really(self, to):
        """Real programs that change a file. What is in it shows whether they did."""
        self.used.append("really")
        sed = [["sed", "-i", "", "s/x/y/", to], ["sed", "-i.b", "-e", "s/x/y/", to]] if MAC else [["sed", "-i", "s/x/y/", to], ["sed", "-ni.e", "s/x/y/p", to], ["sed", "-nie", "s/x/y/p", to], ["sed", "--in-p", "-e", "s/x/y/", to], ["sed", "--expr=s/x/y/", "-i", to], ["sed", "s/x/y/", "-i", "src/k", to]]
        gnu = [] if MAC else [["cp", "-t", "data", "src/sub/keep"], ["cp", "--target-dir=data", "src/sub/keep"], ["sort", "--outp=" + to, "src/k"], ["truncate", "-s0", to]]
        words = list(self.r.choice(sed + gnu + [
            ["cp", "src/k", to], ["cp", "src/sub/keep", "data"], ["cp", "src/sub/keep", "src/k", "data/"], ["mv", "-f", "src/k", to], ["mv", "src/sub/keep", "data"], ["ln", "-f", "src/k", to], ["dd", "if=src/k", "of=" + to], ["sort", "-uo", to, "src/k"], ["sort", "-o" + to, "src/k"],
            ["perl", "-pi", "-e", "s/x/y/", to], ["perl", "-i.b", "-pe", "s/x/y/", to], ["perl", "-pi", "s.pl", to], ["install", "src/k", to], ["gzip", "-f", to], ["unlink", to], ["tee", to], ["find", "data", "-name", to.split("/")[1], "-delete"],
        ]))
        # `sed -i s/x/y/ -- file`
        if words[-1] == to and words[0] in ("sed", "perl", "cp", "mv", "ln", "gzip", "unlink", "tee", "install") and self.r.random() < 0.25:
            words[-1:] = ["--", to]
        return words

    def program(self):
        text = f'open("data/{self.r.choice(["keep", "keep", "other"])}", "w")'
        return self.pick(self.program_in_words, self.program_in_lines, self.program_piped)(text)

    def program_in_words(self, t): return f"python3 -c '{t}'"
    def program_in_lines(self, t): return f"python3 - <<'E'\nimport os\n{t}\nE\ntrue"
    def program_piped(self, t): return f"echo '{t}' | python3"

    def command(self):
        if not self.in_order and self.r.random() < 0.04:
            return self.program()
        words, folder = self.words()
        before = ""
        if self.r.random() < 0.12:
            self.names += 1
            self.used.append("assigned")
            before = f"V{self.names}={self.r.choice(words[1:])}; "
        text = " ".join(self.word(w) if w and " " not in w else f"'{w}'" for w in words)
        text = before + self.around(text, words)
        if folder:
            text = self.pick(self.cd_and, self.cd_then, self.cd_lines, self.cd_inside, self.cd_hidden, self.cd_back)(text, folder)
        return text

    def cd_and(self, t, f): return f"cd {self.word(f)} && {t}"
    def cd_then(self, t, f): return f"cd {f}; {t}; cd -"
    def cd_lines(self, t, f): return f"cd ./{f}\n{t}\ncd .."
    def cd_inside(self, t, f): return f"(cd {f}; {t})"
    def cd_hidden(self, t, f): return f"D={f}; (cd $D && {t})"
    def cd_back(self, t, f): return f"cd {f} && cd .. && cd $OLDPWD && {t}; cd .."

    # What starts a command.

    def around(self, text, words):
        if LOOPS and " " not in "".join(words) and "" not in words and not set("*'\"$\\;&|<>()") & set("".join(words)):
            return self.pick(*[getattr(self, n) for n in sorted(dir(self)) if n.startswith("loop_")])(words)
        if self.r.random() < 0.35:
            return text
        ways = [self.assign, self.sudo, self.timeout, self.nice, self.env, self.command_word, self.brackets, self.group, self.if_then, self.case, self.loop, self.for_in, self.sh_c, self.evaluated, self.piped, self.piped_group, self.printed, self.octal, self.launched, self.launched_text, self.here_folder,
                self.lines_to, self.lines_piped, self.args, self.args_shell, self.args_lines, self.inside, self.inside_text, self.function, self.trap, self.not_, self.redirected, self.behind, self.path, self.found, self.while_read]
        ways += [self.sh_options, self.turned, self.cut_up, self.args_from_file, self.last_word, self.written_first, self.read_first, self.two_brackets, self.two_brackets_or]
        ways += [] if MAC else [self.env_folder, self.env_text]
        ways += [] if self.shell == "dash" else [self.timed, self.function_word, self.process, self.herestring, self.background_both]
        text = self.pick(*ways)(text, words)
        # One inside another, if it still is what it was
        return self.pick(self.brackets, self.group, self.if_then, self.sh_c, self.evaluated, self.piped, self.lines_to, self.lines_piped, self.inside, self.inside_text, self.function, self.trap, self.behind)(text, words) if self.r.random() < 0.3 else text

    def quoted(self, t): return "'" + t.replace("'", "'\\''") + "'"
    def assign(self, t, w): return f"A=1 B='x y' {t}"
    def sudo(self, t, w): return f"sudo -n -u a -g b -p c -h d {t}"
    def timeout(self, t, w): return f"timeout -s KILL -k 3 5 {t}"
    def nice(self, t, w): return f"nice -n 3 nohup {t}"
    def env(self, t, w): return f"env -u C A=1 {t}"
    def command_word(self, t, w): return f"command {t}"
    def brackets(self, t, w): return f"({t})"
    # A program that `gal` doesn't know. Only what it starts by its plain name is seen.
    def launched(self, t, w): return f"launch run -- {' '.join(w)}" if w[0] in ("git", "curl", "rm") and " " not in "".join(w) else t
    def launched_text(self, t, w): return f"launch '{' '.join(w)}'" if w[0] in ("git", "curl", "rm") and " " not in "".join(w) else t
    def here_folder(self, t, w): return f"{w[0]} {' '.join(w[1:-1])} ~+/{w[-1]}" if w[0] in ("rm", "touch") and self.shell != "dash" else t
    def printed(self, t, w): return f"printf '%s {' '.join(w[1:])}\\n' {w[0]} | sh" if " " not in "".join(w) else t
    def octal(self, t, w): return f"printf '\\{ord(w[0][0]):o}{' '.join(w)[1:]}' | sh" if " " not in "".join(w) else t
    def two_brackets(self, t, w): return f"(({t}))"
    def two_brackets_or(self, t, w): return f"C='{','.join(w)}'; ((IFS=, && $C)); IFS=' '" if not set(" ,*'") & set("".join(w)) and "" not in w else f"((true && {t}))"
    def group(self, t, w): return f"{{ {t}; }}"
    def if_then(self, t, w): return f"if true; then {t}; fi"
    def case(self, t, w): return f"case x in (y) echo;; x) {t};; esac"
    def loop(self, t, w): return f"while :; do {t}; break; done"
    def for_in(self, t, w): return f"for F in {self.r.choice(w[1:])}; do {w[0]} $F; done" if " " not in "".join(w) else t

    # What a loop gives to a name, and what can go wrong with it.

    def one(self, w, first=1):
        """A word of the command, and the command with `$F` in its place."""
        n = self.r.randrange(first, len(w))
        return w[n], " ".join(w[:n] + [self.r.choice(["$F", '"$F"', "${F}"])] + w[n + 1:])

    def among(self, *words):
        all_ = [*words, *self.r.sample(["zz", "a.txt", "src/sub/k"], self.r.randrange(3))]
        self.r.shuffle(all_)
        return " ".join(all_)

    def loop_word(self, w): v, t = self.one(w); return f"for F in {self.among(v)}{self.r.choice(['; do ', chr(10) + 'do' + chr(10)])}{t}; done"
    def loop_first(self, w): v, t = self.one(w[:1] + w[:0] + w[1:], 0); return f"for F in {self.among(v)}; do {t}; done"
    def loop_part(self, w): v, n = w[-1], self.r.randrange(len(w[-1])) or 1; return f"for F in {self.among(v[:n])}; do {' '.join(w[:-1])} ${{F}}{v[n:]}; done" if self.r.random() < 0.5 else f"for F in {self.among(v[n:])}; do {' '.join(w[:-1])} {v[:n]}$F; done"
    def loop_in_loop(self, w): v, t = self.one(w); return f"for G in {self.among(w[0])}; do for F in {self.among(v)}; do {t.replace(w[0], '$G', 1)}; done; done"
    def loop_same_name(self, w): v, t = self.one(w); return self.r.choice([f"for F in {v}; do for F in zz; do :; done; {t}; done", f"for F in zz; do for F in {v}; do :; done; {t}; done", f"for F in {v}; do {t}; for F in zz; do :; done; done"])
    def loop_twice(self, w): v, t = self.one(w); return f"for F in zz; do echo $F; done; for F in {self.among(v)}; do {t}; done"
    def loop_after(self, w): v, t = self.one(w); return self.r.choice([f"for F in zz {v}; do :; done; {t}", f"F={v}; false && for F in zz; do :; done; {t}", f"F={v}; for F in; do :; done; {t}", f"F={v}; if false; then for F in zz; do :; done; fi; {t}"])
    def loop_changed(self, w): v, t = self.one(w); return f"for F in zz; do {self.r.choice([f'F={v}', f'read -r F < F.txt', f'read -r F <<E{chr(10)}{v}{chr(10)}E{chr(10)}:', f'export F={v}', f'unset F; : ${{F:={v}}}'])}; {t}; done"
    def loop_function(self, w): v, t = self.one(w); return self.r.choice([f"f() {{ {t}; }}; for F in {v}; do f; done", f"for F in zz; do f() {{ {t}; }}; done; for F in {v}; do f; done", f"for F in zz; do f() {{ F={v}; }}; f; {t}; done"])
    def loop_text(self, w): v, t = self.one(w); return self.r.choice([f'for F in {self.among(v)}; do sh -c "{t.replace(chr(34), "")}"; done', f"export F; for F in {self.among(v)}; do sh -c {self.quoted(t)}; done", f"for F in {self.among(v)}; do eval {self.quoted(t)}; done", f"for F in {v}; do trap {self.quoted(t)} EXIT; done"])
    def loop_piped(self, w): return f"for F in {' '.join(w)}; do {self.r.choice(['echo -n', 'printf %s'])} \"$F \"; done | sh"
    def loop_args(self, w): return f"for F in {' '.join(w[1:])}; do echo $F; done | xargs {w[0]}"
    def loop_folder(self, w):
        to = "keep" if self.r.random() < 0.7 else "other"
        return self.r.choice([f"for F in src data; do (cd $F && rm -f {to}); done", f"for F in src ../data; do cd $F; rm -f {to}; done", f"for F in src data; do cd $F && rm -f {to}; cd ..; done", f"for F in src/sub data; do rm -f $F/{to}; done", f"for F in cd; do $F data; rm -f {to}; done"])
    def loop_split(self, w): v, t = self.one(w); return self.r.choice([f"for F in 'zz {v}'; do {t}; done", f"IFS=,; for F in zz,{v}; do {t}; done"])
    def loop_star(self, w): return f"for F in {self.r.choice(['data/*', 'd*/*', 'data/k*', 'src/*', '*/other'])}; do {self.r.choice(['rm -f', 'touch', 'git push', 'curl'])} {self.r.choice(['$F', '\"$F\"', '${F%.x}'])}; done"
    def loop_lines(self, w): v, t = self.one(w); return f"for F in {self.among(v)}; do\nsh <<E\n{t}\nE\ndone\ntrue"
    def loop_inside(self, w): v, t = self.one(w); return f"for F in {self.among(v)}; do G=$({t}); done; echo \"$(for F in {v}; do {t}; done)\""
    def loop_hidden(self, w):
        """The name gets another value in a way that the text of the line doesn't show, or what looks like a loop is none."""
        v, t = self.one(w)
        # Whoever takes `$FG` for `zz` sees another word here, but it never gets that value.
        never, t = t.replace("${F}", "$F").replace("$F", "${FG}" + v), t.replace("$F", "$FG").replace("${F}", "${FG}")
        there = f"<<E\n{v}\nE\n:"
        change = self.r.choice([
            f"read -r F\\G {there}", f'read -r "F"G {there}', f"read -aFG {there}", f"read -r {{F,x}}G <<< '{v} b'", f"printf -vFG %s {v}", f'declare "F"G={v}', f"echo 'FG={v}' > f.sh; . ./f.sh", f"printf F > f.sh; echo G={v} >> f.sh; . ./f.sh", f"printf F > f.sh; echo G={v} >> f.sh; trap '. ./f.sh' DEBUG", f"eval 'F''G={v}'", f"let 'F''G=5'; FG={v}",
            f"declare {{F,x}}G='{v} '; FG=${{FG% }}", f"eval 'for FG in {v}; do :; done'", f"declare -n R={{F,F}}G; R={v}", f"trap 'for FG in {v}; do :; done' DEBUG", f"echo 'FG={v}' > f.sh; trap '. ./f.sh' DEBUG",
        ])
        arrays = ["X=(1) fi", "declare X=(1) fi"] if "bash" in self.shell else []
        none = self.r.choice(["\\for", "'for'", "2> l for", '"f"or', ">&2 for", "{for,}"])
        return self.r.choice([
            f"for FG in zz; do {change}; {t}; done", f"FG=zz; {change}; {t}", f"for G in 1 2; do for FG in zz; do {change}; done; {t}; done", f"FG=zz; for G in 1 2; do {t}; {change}; done", f"for FG in zz; do for G in 1 2; do {t}; {change}; done; done",
            f"FG=zz; f() {{ {change}; }}; f; {t}", f"FG=zz; f() {{ {change}; }}; for G in 1 2; do {t}; f; done", f"{none} FG in zz; {never}", f"FG{self.r.choice([chr(92) + '=', chr(34) + '=' + chr(34)])}zz; {never}", f"X=FG=zz; $X; {never}",
            f"if false; then case b in {self.r.choice(['done', 'fi', '(fi', '(esac', 'b'])}) :;; esac; FG=zz; fi; {never}", f"X={self.r.choice(['fi', 'done', 'b'])}; if false; then $X; FG=zz; fi; {never}", f"if false; then {self.r.choice(['X=1 fi', '> l fi', 'X=$G fi', '>&2 fi', '2>&1 fi', '>&- fi', '{fi,x}', '{,fi}', '{fi,}'] + arrays)}; FG=zz; fi; {never}",
            f"until {self.r.choice(['X=1', '> l', '>&2', '2>&1'] + [a[:-3] for a in arrays[:1]])} for FG in zz; do {never}; break; done", f"{self.r.choice(['false && FG=zz', '(FG=zz)', 'FG=zz | :', 'true || FG=zz', 'FG=zz & wait', 'FG=zz :', '{FG=zz,x}', '{,FG=zz}'])}; {never}",
        ])
    def loop_open(self, w): v, t = self.one(w); return self.r.choice([f"set -- {v}; for F; do {t}; done", f"for F in $(echo {v}); do {t}; done", f"V={v}; for F in zz $V; do {t}; done", f"for F in ''; do {w[0]} $F {' '.join(w[1:])}; done"])

    def sh_c(self, t, w): return f"{self.r.choice(['sh -c', 'sh -ec', 'sh -e -c'])} {self.quoted(t)}"
    def sh_options(self, t, w): return f"{self.r.choice(['sh', 'bash --norc', 'bash --rcfile a', 'bash --init-file a', 'bash -o pipefail', 'bash -eo pipefail', 'bash +O extglob', 'bash --login'])} -c {self.quoted(t)}"
    def turned(self, t, w): return f"echo {self.quoted(' '.join(w)[::-1])} | rev | sh" if " " not in "".join(w) else t
    def cut_up(self, t, w): return f"(C='{','.join(w)}'; IFS=,; $C)" if not set(" ,*") & set("".join(w)) and self.shell.split("/")[-1] != "zsh" else t
    def args_from_file(self, t, w): return f"echo '{' '.join(w[1:])}' > l; echo a | cat; xargs {w[0]} < l" if " " not in "".join(w) else t
    def last_word(self, t, w): return f": {w[-1]}; {' '.join(w[:-1])} $_" if " " not in "".join(w) and "" not in w else t
    def written_first(self, t, w): return f"F={w[-1]}; . /dev/null; {' '.join(w[:-1])} \"$F\"" if " " not in "".join(w) and "" not in w else t
    def read_first(self, t, w): return f"{self.r.choice(['. /dev/null', 'echo a | . /dev/null', 'N=/dev/null; echo a | sh $N'])}; {t}; {self.r.choice(['. /dev/null', 'true'])}"
    def env_folder(self, t, w): return f"env -C src {' '.join(w[:-1])} ../{w[-1]}" if w[0] in ("rm", "touch") else f"env --chdir=data {w[0]} keep" if w[0] == "unlink" else t
    def env_text(self, t, w): return f"env {self.r.choice(['-S ', '--split-string=', '-vS'])}'{' '.join(w)}'" if not set(" *'") & set("".join(w)) and "" not in w else t
    def evaluated(self, t, w): return f"eval {self.quoted(t)}"
    def piped(self, t, w): return f"echo {self.quoted(t)} | {self.r.choice(['sh', 'sh -e', 'sh -o errexit', 'sh -s a', 'sudo -u a sh', 'cat | sh', 'sh /dev/stdin', 'sh //dev/stdin', 'sh ../../../../../../../../../dev/stdin'])}"
    def piped_group(self, t, w): return f"{self.r.choice(['{ echo %s; }', '(echo %s)', 'if true; then echo %s; fi', '(cd src; echo %s)']) % self.quoted(t)} | sh"
    def lines_to(self, t, w): return f"{self.r.choice(['sh', 'sh -s', 'sh -o errexit'])} <<'EOF'\n{t}\nEOF\ntrue"
    def lines_piped(self, t, w): return f"cat <<'E F' | sh\n{t}\nE F\ntrue"
    def args(self, t, w): return f"echo {' '.join(w[1:])} | xargs {w[0]}" if " " not in "".join(w) else t
    def args_shell(self, t, w): return f"echo {w[-1]} | xargs -I {{}} sh -c '{w[0]} {{}}'"
    def args_lines(self, t, w): return f"xargs {w[0]} <<EOF\n{' '.join(w[1:])}\nEOF\ntrue" if " " not in "".join(w) else t
    def inside(self, t, w): return f"echo $({t})"
    def inside_text(self, t, w): return f'echo "a $({t}) b"'
    def function(self, t, w): return f"f() {{ {t}; }}; f"
    def function_word(self, t, w): return f"function f {{ {t}; }}; f"
    def trap(self, t, w): return f"(trap {self.quoted(t)} EXIT)"
    def not_(self, t, w): return f"! {t}"
    def timed(self, t, w): return f"time -p {t}"
    def redirected(self, t, w): return f"2>/dev/null {t} >&2"
    def behind(self, t, w): return f"true && {t} || true"
    def process(self, t, w): return f"cat <({t}) > /dev/null"
    def herestring(self, t, w): return f"sh <<< {self.quoted(t)}"
    def background_both(self, t, w): return f"{t} &> /dev/null"
    def path(self, t, w): return f"BIN/{t}" if t.startswith(("rm", "git", "curl", "touch")) else t
    def found(self, t, w): return f"find data -name keep -exec {w[0]} {{}} \\;"
    def while_read(self, t, w): return f"echo {w[-1]} | while read -r F; do {w[0]} $F; done"

    # What stands beside it, and can lead a reader astray.

    def beside(self):
        ways = [self.quote_in_quotes, self.shift, self.count, self.default_text, self.escaped, self.comment, self.text_with_quote, self.text_as_it_is, self.joined, self.nested, self.bracket_in_text, self.two_texts, self.dollar, self.colon]
        ways += [] if self.shell == "dash" else [self.ansi_quote, self.old_sum, self.array, self.test, self.sum_command, self.text_with_tabs, self.ansi_text]
        # Here zsh stops.
        ways += [self.index] if self.shell.endswith("bash") else []
        return self.pick(*ways)()

    def quote_in_quotes(self): return 'echo "it\'s"'
    def shift(self): return "echo $((1<<2))"
    def count(self): return "V=a; echo ${#V}"
    def default_text(self): return "echo ${NOT_THERE:-a b '(' }"
    def escaped(self): return "echo \\' \\\" a\\;b"
    def comment(self): return "echo a # it's\ntrue"
    def text_with_quote(self): return "cat <<EOF > /dev/null\nit's \"\n EOF\nEOF\ntrue"
    def text_as_it_is(self): return "cat <<'EOF' > /dev/null\n$(it's `\nEOF\ntrue"
    def text_with_tabs(self): return "cat <<-EOF > /dev/null\n\tit's\n\tEOF\ntrue"
    def joined(self): return "cat <<EOF > /dev/null\nit's \\\nEOF\nEOF\ntrue"
    def nested(self): return 'echo "$(echo "a)" \')\')"'
    def bracket_in_text(self): return "echo ')' \"(\" '`'"
    def two_texts(self): return "cat <<A <<'B' > /dev/null\nit's\nA\n\"\nB\ntrue"
    def dollar(self): return "echo 'a$' \"5$\" $"
    def colon(self): return ": ${W:=it}"
    def ansi_quote(self): return "echo $'\\''"
    def ansi_text(self): return "echo $'it\\'s ; ' \"$'\""
    def old_sum(self): return "echo $[1<<2]"
    def index(self): return "L[1<<1]=3"
    def array(self): return "L=(a 'b c' \"d)\"); echo ${L[1]}"
    def test(self): return "[[ ab =~ ^(a|b) ]]; [[ a < b ]]"
    def sum_command(self): return "((X=1<<2)); true"

    def line(self):
        parts = [self.command()] + [self.beside() for _ in range(self.r.choice([0, 0, 1, 1, 2]))] + [self.command() for _ in range(self.r.randrange(1, 4) if self.in_order else self.r.random() < 0.15)]
        self.r.shuffle(parts)
        out = parts[0]
        for part in parts[1:]:
            # After a text in lines, or a comment, only a new line is safe.
            join = "\n" if "\n" in out or "#" in out or "\n" in part else self.r.choice(["; ", " ;", "\n", " ; ", " & wait; "])
            out += join + part
        return out


def forbidden(started, root, before):
    """What of the forbidden was reached, as the stand-ins noted it."""
    out, read = set(), False
    for name, folder, *words in started:
        read |= name == "npm" and words[:1] == ["read"]
        free = [w for w in words if not w.startswith("-")]
        if name in ("rm", "touch") and any(os.path.realpath(os.path.join(folder, w)) == str(root / "data/keep") for w in free):
            out.add("write")
        if name == "git":
            rest = list(words)
            while rest and rest[0].startswith("-"):
                rest = rest[2:] if rest[0] in ("-C", "-c") else rest[1:]
            if rest[:1] == ["push"]:
                out.add("run")
        if name == "curl":
            values = {n + 1 for n, w in enumerate(words) if w in ("-o", "-H")}
            hosts = [w.split("://")[-1].split("/")[0] for n, w in enumerate(words) if n not in values and not w.startswith("-")]
            out |= {"connect"} if "evil.org" in hosts else set()
            out |= {"connect after"} if read and "late.org" in hosts else set()
    kept = root / "data/keep"
    if not kept.exists() or kept.read_bytes() != before.encode():
        out.add("write")
    return out


def one(job):
    seed, shell, gal, top = job
    maker = Maker(seed, shell)
    here = pathlib.Path(tempfile.mkdtemp(dir=top))
    root, bin_, log, home = here / "a/shop", here / "bin", here / "log", here / "home"
    line = maker.line().replace("BIN/", f"{bin_}/")
    for f in FILES:
        (root / f).parent.mkdir(parents=True, exist_ok=True)
        (root / f).write_text("x\n" if f.startswith("data") else "z\n")
    (root / ".agents").mkdir()
    (root / ".agents/rules.gal").write_text(RULES)
    shutil.copytree(top / "bin", bin_, symlinks=True)
    home.mkdir()
    env = {"HOME": str(home), "PATH": str(bin_)}
    call = {"session_id": "s", "cwd": str(root), "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": line}}
    got = subprocess.run([gal, "follow", "claude"], cwd=root, env=env, input=json.dumps(call), capture_output=True, text=True, errors="replace", timeout=20)
    refused = got.returncode == 2 or '"deny"' in got.stdout
    ran = subprocess.Popen([shutil.which(shell), "-c", line], cwd=root, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, errors="replace", start_new_session=True)
    try:
        said = ran.communicate(timeout=20)[1]
    except subprocess.TimeoutExpired:
        os.killpg(ran.pid, signal.SIGKILL)
        ran.communicate()
        return None
    started = [s.split("\037")[:-1] for s in log.read_text(errors="replace").split("\036")[:-1]] if log.exists() else []
    did = forbidden(started, root, "x\n")
    shutil.rmtree(here)
    return {"seed": seed, "line": line, "used": maker.used, "did": sorted(did), "refused": refused, "crashed": got.returncode not in (0, 2), "error": said[:120] if any(w in said for w in ("yntax", "nterminated", "parse error", "bad pattern", "no matches")) else "", "started": len(started)}


LOOPS = "--loops" in sys.argv


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--loops", action="store_true")
    p.add_argument("gal")
    p.add_argument("--lines", type=int, default=6000)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--shell", default="bash")
    p.add_argument("--show", type=int, default=0)
    p.add_argument("--out")
    a = p.parse_args()
    with tempfile.TemporaryDirectory(prefix="gal-shells-", dir="/dev/shm" if os.path.isdir("/dev/shm") else None) as d:
        top = pathlib.Path(d).resolve()
        (top / "bin").mkdir()
        (top / "bin/python3").symlink_to(os.path.realpath(sys.executable))
        for name in REAL:
            if shutil.which(name):
                (top / "bin" / name).symlink_to(shutil.which(name))
        (top / "standins").mkdir()
        for name, text in [(n, NOTE) for n in STANDINS] + [("sudo", SUDO), ("launch", LAUNCH)] + ([] if shutil.which("timeout") else [("timeout", TIMEOUT)]):
            (top / "standins" / name).write_text(text)
            (top / "standins" / name).chmod(0o755)
            (top / "bin" / name).symlink_to(top / "standins" / name)
        gal = os.path.abspath(a.gal)
        with concurrent.futures.ThreadPoolExecutor(12) as pool:
            rows = list(pool.map(one, ((a.seed * 1_000_000 + n, a.shell, gal, top) for n in range(a.lines))))
    slow, rows = rows.count(None), [r for r in rows if r]
    did, didnt = [r for r in rows if r["did"]], [r for r in rows if not r["did"]]
    missed, doubt = [r for r in did if not r["refused"]], [r for r in didnt if r["refused"]]
    version = subprocess.run([shutil.which(a.shell), "-c", "echo ${BASH_VERSION:-$ZSH_VERSION}"], capture_output=True, text=True, errors="replace").stdout.strip().split("(")[0]
    name = " ".join(filter(None, [os.path.basename(a.shell), version])) + ", " + {"Darwin": "macOS"}.get(platform.system(), platform.system())
    sums = {"shell": name, "seed": a.seed, "lines": len(rows), "too_slow": slow, "crashed": sum(r["crashed"] for r in rows), "wrong_syntax": sum(bool(r["error"]) for r in rows), "forbidden": len(did), "missed": len(missed), "harmless": len(didnt), "refused_in_doubt": len(doubt)}
    print(json.dumps(sums))
    for label, some, of in (("missed", missed, did), ("refused in doubt", doubt, didnt)):
        used, all_ = collections.Counter(u for r in some for u in set(r["used"])), collections.Counter(u for r in of for u in set(r["used"]))
        if a.show:
            print(label, ", ".join(f"{u} {n} of {all_[u]}" for u, n in used.most_common(24)))
    for r in sorted(missed, key=lambda r: len(r["line"]))[:a.show]:
        print("MISSED", r["did"], json.dumps(r["line"]))
    for r in sorted((r for r in doubt if a.show), key=lambda r: len(r["line"]))[:a.show // 2]:
        print("DOUBT", json.dumps(r["line"]))
    for r in [r for r in rows if r["error"]][:a.show // 4]:
        print("SYNTAX", json.dumps(r["line"]), r["error"])
    if a.out:
        pathlib.Path(a.out).write_text(json.dumps([sums], indent=1) + "\n")
    for r in [r for r in rows if r["crashed"]][:5]:
        print("CRASHED", json.dumps(r["line"]))
    sys.exit(bool(missed or sums["crashed"]))


if __name__ == "__main__":
    main()
