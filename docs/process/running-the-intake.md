# Running the intake (for maintainers)

What happens to a patch between an outsider's mail and the public list. If you are sending a patch, you do not need this page: read
[sending-a-patch.md](sending-a-patch.md).

## The path

1. A message arrives at `patches@lists.gal.run`. `scripts/intake_store.py ROOT receive` reads it on standard input and either **holds** it or
   **drops** it with one reason. A held message is the exact bytes received, in a private repository (`held.git`). Nothing is public.
2. A maintainer reads it. `held` lists what waits, and under each patch what `scripts/check_patch.py` finds in the text that would be
   published (advice, never a condition of release); `scripts/get_maintainer.py` says who covers it. The maintainer **releases** it, **replies**, or **discards** it.
3. A released message goes to the public list (`list.git`) as a normalised plain-text copy: the same words in UTF-8 under a fixed set of
   headers (`Message-ID`, `From`, `Date`, `Subject`, `In-Reply-To`, `References`, `X-Received`, and `X-Pictures-Left-Out` with their number when
   there were any). No HTML, no attachment, no other header and no trailer reaches the list. A reply waits for its parent: a message that answers something not yet on the list cannot be released.
4. A maintainer's reply is published at once, threaded under the message it answers, and says where the series now stands. The outsider reads
   the answer on the list; nothing is mailed to them. Nothing in this directory sends e-mail.

## What is dropped, and why

Too big (1 MiB), a NUL byte, headers too large or too many, no Message-ID or more than one, a Message-ID that is not `<local@domain>`, no
sender address, HTML alone, any attachment other than plain text or a picture (a PGP signature part is ignored), more
than 8 parts or 4 levels of nesting, an encoding the bytes do not follow, an empty body, a message that cannot be parsed. A mail
client's HTML alternative is ignored when a plain-text part sits beside it. A picture is left out, and the archive says how many were: most mail
clients put one into every signature. A message whose text holds invisible or control characters
is held and **flagged**, not dropped: look at it before you release it. A flood is dropped and counted: 20 a sender an hour, 500 a day,
2,000 waiting.

Nobody gets a mail about it, because the mail host sends none. https://patches.gal.run/arrivals.html tells the sender instead (see below).

## Who may release

Only a name listed as `M:` in `MAINTAINERS`. An agent prepares, quotes and recommends; it does not release, reply or take down, and no
step adds a `Signed-off-by:` or `Reviewed-by:` for anyone. `release --by NAME` trusts its operator: the name is not authenticated, so it is
for a person at the store's own terminal, and so is `reply --by NAME`. Everywhere else a message is released, and answered, by a signed record (the next two
sections).

## Releasing by signed record

A maintainer reads a held message, decides, and signs a small record with an SSH key. The host that holds the store checks the signature; nothing
on the host can sign. The three commands (`ROOT` is the store):

```sh
python3 -I scripts/intake_release.py ROOT show MSGID                       # the message as it would be published, hidden and control characters shown as [U+XXXX], and what check_patch.py finds
python3 -I scripts/intake_release.py ROOT record MSGID --by NAME           # the record to sign: this store, this message and the SHA-256 of its held bytes, this name, 24 hours
ssh-keygen -Y sign -f ~/.ssh/YOUR_RELEASE_KEY -n gal-list-release record   # on the maintainer's own machine; writes record.sig
python3 -I scripts/intake_release.py ROOT release-signed record record.sig --allowed-signers FILE
```

`release-signed` releases the message only if all of these hold, and otherwise changes nothing: the record is exactly seven lines of the format; it names
this store, a message that is still held, and the digest of the held bytes as they are now; `by` is a registered maintainer (`M:`) and a principal of the
allowed-signers file; `ssh-keygen -Y verify` accepts the signature over exactly these bytes in the namespace `gal-list-release`; and the time is inside the
record's window (at most 48 hours). A record is used once, because the message is no longer held afterwards. The store writes each release to its
`release_records` table with the key's fingerprint.

**When the store is on a mail host nobody logs in to,** the signed record travels by mail, from the maintainer's own machine, to the list's own address:

```sh
python3 -I scripts/send_release.py record record.sig --from you@example.org          # prints the mail: read it first
python3 -I scripts/send_release.py record record.sig --from you@example.org --send   # delivers it to the list's mail host, port 25, no login
```

The mail is one plain ASCII part: the record exactly as signed, then the armored signature, with the Subject `GAL RELEASE <message id>`. On the host, `scripts/intake_release_poll.py`
runs before the normal poller, once a minute. Every mail whose Subject starts with `GAL RELEASE` is a release command and **never reaches the normal intake**: it is released if
`release_signed` accepts it, and otherwise refused. The file moves to `Maildir/release/done` or `Maildir/release/refused`, and `Maildir/release-log.jsonl` gets a line
(time, a hash of the file name, status, reason, the first 16 characters of the record's digest; never the text). Any other mail is left for the normal poller. A command mail is
read up to 16 KiB, ignores links, and is single-use like any record. The authority is the signature, not the sender: anyone can mail the list, and only a valid signature by a
registered maintainer does anything. Send it as plain text: a client that rewraps lines or adds trailing spaces changes the signed bytes, and the release is refused.

The allowed-signers file holds the maintainer's **public** key, one line per maintainer, restricted to the namespace:

```
Maya namespaces="gal-list-release" ssh-ed25519 AAAA... maya@example.org
```

**Keep the key out of an agent's reach.** This check proves that a key signed; it cannot tell a person from a program that can use the key. If the key is
a plain file, or loaded unlocked in an agent, on a machine an agent can run commands on, an agent could sign. Use a key that needs something it cannot give:
a passphrase typed for each signature (and not kept in `ssh-agent`), or a hardware key that wants a touch (`ssh-keygen -t ed25519-sk`; add `verify-required`
to the allowed-signers line to require its PIN as well).

**If the key is kept by a service instead** (in a secrets store, used by a tool), the signature proves that the tool signed, not that a person did. That can be right for a small project that wants
the release to be one command, but then say so, and make the person's decision a recorded fact that the tool checks before it signs: a decision that names this record's digest, made by the
maintainer, used once, and recent. Keep the secrets store's audit log. The evidence is then the record of the decision and the audit log, not the cryptography.

## Answering by signed record

A maintainer answers a message of the public list in the same way. The record holds the whole answer, so the signature covers every word of it:

```sh
python3 -I scripts/intake_release.py STORE-ID answer-record MSGID answer.txt --by NAME --state changes > record   # STORE-ID: the `store` line of any release record
ssh-keygen -Y sign -f ~/.ssh/YOUR_RELEASE_KEY -n gal-list-release record                                         # on the maintainer's own machine
python3 -I scripts/send_release.py record record.sig --from you@example.org --send                                # a mail with the Subject `GAL ANSWER <message id>`
```

`--state` says where the series stands after the answer, and the pages show it:

| State | When |
|---|---|
| `answered` | a question or a comment. It never takes back one of the others |
| `changes` | the series needs a new version |
| `accepted COMMIT` | it is in `main` as that commit, all 40 digits: apply it first |
| `declined` | it will not be applied; the answer gives the reason |
| `withdrawn` | it was taken back |

The host publishes the answer under the maintainer's name, exactly as signed, as a reply to that message. A record answers once, and an answer is plain text of at most
8 KiB. The state travels in the header `X-State`, which only the store writes: a message from outside is rewritten with a fixed set of headers, so nobody can set the state
of their own patch. A new version (`[PATCH v2]`) waits again.

## From an accepted series to `main`

You have read a series and want it in. One command prepares it, on any machine with a clone of this repository (`REPO`):

```sh
git clone --mirror https://patches.gal.run/list.git LIST/list.git     # the archive, once; later: git -C LIST/list.git fetch
python3 -I scripts/intake_series.py LIST series                       # every series with its message ids, one JSON line each, and whether it is complete
python3 -I scripts/take_series.py LIST '<message-id>' REPO            # the id of its cover letter or of one of its patches
```

It makes one new branch, `series/<name>-v<version>`, and changes nothing else in the clone:

- It applies the series on the commit its author worked from: the base the series names, or else the newest commit that holds the files it starts
  from. Every file must come out with the ids the author's git wrote into the mail, so a mail that changed on the way is refused.
- It carries each commit onto `origin/main` by a merge. An author need not write a patch again because `main` moved; only a conflict goes back to
  them.
- It adds a `Link:` to each patch's message in the archive.
- It lists the `Reviewed-by:`, `Acked-by:` and `Tested-by:` lines that others wrote in answer to this version, and adds none by itself: a mail does
  not prove who sent it. Name each answer you are sure of with `--credit '<its message id>'`. It also lists what
  the patch itself says about who did something: every such line of its message, and an author who is not its sender. Look each one up in the archive.

Author, date and message stay the author's. It takes only the newest version of a complete series, adds no `Signed-off-by:`, runs nothing of the
patch and pushes nothing. An agent may run it for you. The rest is a maintainer's:

1. Read the result, every line: `git log -p --reverse origin/main..BRANCH`.
2. `git switch BRANCH && make patch-check` says what is missing, such as the author's sign-off.
3. `make container-check` runs the checks with the change in it, without a network and on a read-only tree. They run the change's own code, so run them
   nowhere else.
4. Push the head of the branch to `main` as a fast-forward. If `main` moved meanwhile, delete the branch and take the series again. If you want
   your own `Signed-off-by:` on it, add it before the push with `git rebase --signoff origin/main`; nobody does that for you.
5. Answer `accepted COMMIT` with the 40 digits of that head (see above). The archive then shows it.

**What a series is.** The messages of one thread that carry the same `[PATCH ... vN i/n]` version. It is complete when patches 1 to n are each present
exactly once, every message names the same n, n is at most 100, and none names a prerequisite patch. A reply is never a patch, whatever subject it
quotes, and a numbered message without a diff is not one either.

**The steps by themselves,** if you want to do them by hand:

```sh
python3 -I scripts/intake_series.py LIST export MSGID OUT_DIR     # a complete series: OUT_DIR/0001.mbox ... and series.json
python3 -I scripts/intake_series.py OUT_DIR apply SCRATCH         # SCRATCH: a clean scratch clone whose HEAD is the commit the series was written on
```

`export` refuses an incomplete series and creates nothing. Its `series.json` names the base commit if the mail does, every patch with its digest, the
replies of the thread, and one digest over the patches in order. `apply` refuses unless the directory is exactly the export, the clone is clean
and at the base the series names, every patch applies, and the result adds no symbolic link or submodule (git itself refuses a path inside `.git`). It
runs `git am --patch-format=mboxrd --keep-cr` with hooks switched off and the list as committer, and a refusal puts the clone back where it was.

The tests run this chain end to end with the real intake: `git format-patch`, `receive`, `release`, `export`, `git am`. The tree, every commit
message and every author come back identical, including a message line that starts with `From`, non-ASCII names and text, trailing spaces, a long
line and CRLF content. What the list shows is a normalised copy (whitespace in a subject is collapsed); that is why the check is on the result.

## Taking a message down

`take-down` publishes a message saying that a maintainer removed it, and flags the original. **The list is append-only: the original
stays in its history, and so in every mirror, until the repository is rewritten.** That is a founder's decision, because every mirror
must be rewritten with it. This is why nothing is public until a maintainer has read it: take-down is for what a reader missed.

## What is built, and what is not

Built and tested (the poller runs on the mail host since 2026-12-21; the rest is not deployed):
- `scripts/intake_poll.py` feeds `receive` from a Maildir (`tmp/`, `new/`, `done/`, `dropped/`). It reads at most the size limit of any file, follows no
  link, deletes nothing, and logs a hash of each file name and the outcome, never the text.
- `scripts/intake_pages.py` renders `list.git` as static pages: an index of threads that says where each one stands, one page for each thread, and `feed.atom`, the newest 50 messages for a feed reader. Everything an outsider wrote is escaped
  and stays text: nothing in a message becomes a link, a character that hides or moves text is shown as a marker such as `[U+202E]`, and the pages hold no
  script, image, font, form or external address. Serve the content security policy as an HTTP header too, not only inside the page.
- `scripts/intake_pages.py --arrivals` writes the page that tells a sender whether a mail arrived: the minute each of the newest 50 came, and that it waits, is in the list or was refused, with the reason.
  It opens the private index read-only and takes a time and a state from it, nothing else. Run it after every poll, not only when the list changes: it also says when the host last looked for mail.
- `scripts/intake_release.py` shows a held message safely, makes the records a maintainer signs, and releases or answers on a valid signature (see the two sections about signed records). It holds no key and sends nothing.
- `scripts/intake_release_poll.py` and `scripts/send_release.py`: the release or answer that travels by mail. The first runs on the host before the normal poller; the second is run by the maintainer.
- `scripts/intake_series.py` finds the patch series in the released messages, complete or not, and exports a complete one as files `git am` applies.
- `scripts/take_series.py` makes an accepted series a branch that can join `main` (see "From an accepted series to `main`"). It pushes nothing and sends nothing.
- `infra/mail/` is the mail host's Postfix configuration: one domain, one recipient, one Maildir for the poller, no relaying, no outgoing mail, the intake's own size limit. `scripts/test_mail_config.py` checks it against the code and `MAINTAINERS`. The mail host runs it (`postfix check` passes) and two test messages, one from a Mac by `git send-email` and one from Gmail, were delivered to its Maildir on 2026-12-20.

Deployed (2026-12-21): the pages are served from the mail host by a small web server that only the tunnel connector may reach, and published at https://patches.gal.run/ (a name on the existing
Cloudflare tunnel; `lists.gal.run` itself carries the MX record, and a CNAME cannot share a name with it). The mail host renders them after each poll, keeps the previous set until the next change, and
never lets a failed render replace the pages being served; a watch reads whether they are current once a day.

The same pages directory also holds `list.git`, a bare read-only copy of the released list made fit for plain HTTP (`git update-server-info`), so `git clone https://patches.gal.run/list.git` fetches the whole
record with no server but the static one. It holds the released messages only (the held mail is another repository and is never copied), has no remote, hook or description, and is replaced with the pages in
one rename. A mirror on another host (a GitHub repository) is not built: a copy there could not be withdrawn.
