# Running the intake (for maintainers)

What happens to a patch between an outsider's mail and the public list. If you are sending a patch, you do not need this page: read
[sending-a-patch.md](sending-a-patch.md).

## The path

1. A message arrives at `patches@lists.gal.run`. `scripts/intake_store.py ROOT receive` reads it on standard input and either **holds** it or
   **drops** it with one reason. A held message is the exact bytes received, in a private repository (`held.git`). Nothing is public.
2. A maintainer reads it. `held` lists what waits, and under each patch what `scripts/check_patch.py` finds in the text that would be
   published (advice, never a condition of release); `scripts/get_maintainer.py` says who covers it. The maintainer **releases** it, **replies**, or **discards** it.
3. A released message goes to the public list (`list.git`) as a normalised plain-text copy: the same words in UTF-8 under a fixed set of
   headers (`Message-ID`, `From`, `Date`, `Subject`, `In-Reply-To`, `References`, `X-Received`). No HTML, no attachment, no other header
   and no trailer reaches the list. A reply waits for its parent: a message that answers something not yet on the list cannot be released.
4. A maintainer's reply is published at once, threaded under the message it answers. The outsider reads the answer on the list; nothing
   is mailed to them. Nothing in this directory sends e-mail.

## What is dropped, and why

Too big (1 MiB), a NUL byte, headers too large or too many, no Message-ID or more than one, a Message-ID that is not `<local@domain>`, no
sender address, HTML alone, any attachment other than plain text (a PGP signature part is ignored), more
than 8 parts or 4 levels of nesting, an encoding the bytes do not follow, an empty body, a message that cannot be parsed. A mail
client's HTML alternative is ignored when a plain-text part sits beside it. A message whose text holds invisible or control characters
is held and **flagged**, not dropped: look at it before you release it. A flood is dropped and counted: 20 a sender an hour, 500 a day,
2,000 waiting.

## Who may release

Only a name listed as `M:` in `MAINTAINERS`. An agent prepares, quotes and recommends; it does not release, reply or take down, and no
step adds a `Signed-off-by:` or `Reviewed-by:` for anyone. The store trusts its operator: `--by NAME` is not authenticated here, so
releasing is a command a person runs on the store's host.

## From a released series to a tree

A series on the list is the messages of one thread that carry the same `[PATCH ... vN i/n]` version. `scripts/intake_series.py` lists them and says
whether each is **complete**: patches 1 to n each present exactly once, every message naming the same n, n at most 100, and no prerequisite patches.
A reply is never a patch, whatever subject it quotes, and a numbered message without a diff is not one either.

```sh
python3 -I scripts/intake_series.py ROOT series                    # every series, one JSON line each, with its problems
python3 -I scripts/intake_series.py ROOT export MSGID OUT_DIR      # a complete one: OUT_DIR/0001.mbox ... and series.json
```

`export` refuses an incomplete series and creates nothing. Its `series.json` names the base commit (from `git format-patch --base`), every patch
with its digest, the replies of the thread, and one digest over the patches in order. Apply the files in a scratch clone, on a base you have
checked, with hooks off, and read the result before anything is pushed:

```sh
git clone REPO work && git -C work checkout --detach BASE
git -C work -c core.hooksPath=/dev/null am --patch-format=mboxrd --keep-cr OUT_DIR/0*.mbox
```

The tests run this chain end to end with the real intake: `git format-patch`, `receive`, `release`, `export`, `git am`. The tree, every commit
message and every author come back identical, including a message line that starts with `From`, non-ASCII names and text, trailing spaces, a long
line and CRLF content. What the list shows is a normalised copy (whitespace in a subject is collapsed); that is why the check is on the result.

## Taking a message down

`take-down` publishes a message saying that a maintainer removed it, and flags the original. **The list is append-only: the original
stays in its history, and so in every mirror, until the repository is rewritten.** That is a founder's decision, because every mirror
must be rewritten with it. This is why nothing is public until a maintainer has read it: take-down is for what a reader missed.

## What is built, and what is not

Built and tested, not deployed:
- `scripts/intake_poll.py` feeds `receive` from a Maildir (`tmp/`, `new/`, `done/`, `dropped/`). It reads at most the size limit of any file, follows no
  link, deletes nothing, and logs a hash of each file name and the outcome, never the text.
- `scripts/intake_pages.py` renders `list.git` as static pages: an index of threads and one page for each thread. Everything an outsider wrote is escaped
  and stays text: nothing in a message becomes a link, a character that hides or moves text is shown as a marker such as `[U+202E]`, and the pages hold no
  script, image, font, form or external address. Serve the content security policy as an HTTP header too, not only inside the page.

- `scripts/intake_series.py` reads the released messages and finds the patch series in them, complete or not, and exports a complete one as files `git am` applies (see "From a released series to a tree"). It applies nothing and sends nothing.
- `infra/mail/` is the mail host's Postfix configuration: one domain, one recipient, one Maildir for the poller, no relaying, no outgoing mail, the intake's own size limit. `scripts/test_mail_config.py` checks it against the code and `MAINTAINERS`. The mail host runs it (`postfix check` passes) and two test messages, one from a Mac by `git send-email` and one from Gmail, were delivered to its Maildir on 2026-12-20.

Not built, or not deployed (each is a decision for the founder):
- the poller on the mail host: the host accepts mail for `patches@lists.gal.run` and keeps each message in its Maildir, but nothing there reads the Maildir into the intake yet (a store on the host and `intake_poll.py` on a timer: a release of the host's code);
- the read-only mirror of `list.git` to a public repository, and the hosting of the pages, a website deploy;
- release by signed record instead of a name typed by a person at a terminal.

Until they are deployed, nobody is onboarded through this path: the docs promise replies in the public archive, and the archive is not public yet.
