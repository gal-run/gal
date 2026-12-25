# Your first patch

A worked example, from nothing to a sent series: you reproduce one of the studies and record the result. It touches one file, needs no
review of someone else's reasoning, and is useful whatever the outcome.

You need git with `git send-email` (on Debian and Ubuntu it is a separate package: `sudo apt install git-email`), Python 3, and a mail
account that can send plain text. Allow an hour.

## 1. Get the code

GitHub holds a read-only copy. Clone it:

```sh
git clone https://github.com/gal-run/gal.git
cd gal
git switch -c reproduce-008
```

Tell git who you are, as you want to appear in the history, with an address you read:

```sh
git config user.name "Your Name"
git config user.email "you@example.org"
```

## 2. Run a study's check

Pick a project from `research/agent-configuration/` that has a `check.sh` and read its README for what it needs. For example:

```sh
cd research/agent-configuration/008-behavioral-conformance
cat README.md | head -60        # what it needs and what it does
bash check.sh                     # `bash`, because some of the check scripts are not marked executable
cd ../../..
```

Note what happened: whether it passed, the last lines of its output if it did not, your operating system, and the versions of the tools
it used (`python3 --version`, and whatever else the README names).

## 3. Record it

Add a row at the end of the table in `research/agent-configuration/REPRODUCTIONS.md`: the date, the project, the commit
(`git rev-parse --short HEAD`), your system and tool versions, the result, and a note. Keep it to one line.

## 4. Commit it, signed

```sh
git add research/agent-configuration/REPRODUCTIONS.md
git commit -s
```

In the editor, write:

```
research/agent-configuration: record a reproduction of 008 on <your system>

I ran research/agent-configuration/008-behavioral-conformance/check.sh at
<commit> on <system> with <tool versions>. It <passed | failed with ...>.
<One sentence about anything that surprised you or that the README did not say.>
```

`-s` adds your `Signed-off-by:` line. Your name and address there are what the sign-off certifies ([submitting-patches.md](submitting-patches.md)).

## 5. Make the patch and check it

```sh
git format-patch -o outgoing/ origin/main
python3 -I scripts/check_patch.py outgoing/*.patch
python3 -I scripts/get_maintainer.py --diff outgoing/*.patch
```

The checker should say `ok`. The second command tells you the area your change falls in.

## 6. Send it

```sh
git send-email --to patches@lists.gal.run outgoing/*.patch
```

The first time, git needs to know your mail account: [sending-a-patch.md](sending-a-patch.md) has the four lines for Gmail. You can also paste the patch
into a plain-text mail.

## 7. Wait, read the archive, answer

A few minutes after you send it, https://patches.gal.run/arrivals.html shows that each mail arrived, or why it was refused.
Your series will appear in the public archive once a maintainer has released it, with where it stands and the replies under it. Follow
https://patches.gal.run/feed.atom in a feed reader to hear of an answer. If it is asked to change, edit,
commit again (`git commit --amend -s` or a new commit), and send `-v2` as a reply to your first message. If it is accepted, you will see
your commit in the repository, with your name on it and a `Link:` to the thread.
