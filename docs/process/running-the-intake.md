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

- `infra/mail/` is the mail host's Postfix configuration: one domain, one recipient, one Maildir for the poller, no relaying, no outgoing mail, the intake's own size limit. `scripts/test_mail_config.py` checks it against the code and `MAINTAINERS`; Postfix itself has not read it yet.

Not built, or not deployed (each is a decision for the founder):
- the mail host for `lists.gal.run`: a mail server that accepts mail for `patches@lists.gal.run` and writes each message into the Maildir the poller reads. It is new infrastructure (a host, DNS records, a port opened on the router), made as code, and a security deploy;
- the read-only mirror of `list.git` to a public repository, and the hosting of the pages, a website deploy;
- release by signed record instead of a name typed by a person at a terminal.

Until they are deployed, nobody is onboarded through this path: the docs promise replies in the public archive, and the archive is not public yet.
