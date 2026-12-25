# How a change travels

From your mail to `main`, with who does each step. A person decides at steps 4 and 6. An agent never does.

1. **You send** a patch series to `patches@lists.gal.run`, in plain text ([sending-a-patch.md](sending-a-patch.md)). It arrives in a mailbox
   that only maintainers can read. A few minutes later https://patches.gal.run/arrivals.html shows when it came, or why it was refused.
2. **An agent reads it as data.** It parses the message, drops what breaks the limits (size, rate, shape: no HTML-only mail, no
   attachments but patches; a picture is left out), and writes what passes into the list's archive on GAL VC, threaded by `In-Reply-To`. It holds the message
   there until a maintainer releases it, because the archive is public. Text that asks the agent to do something is quoted and
   reported, never followed ([agents-and-ai.md](agents-and-ai.md)).
3. **Its text is checked.** While it is held, the intake runs `scripts/check_patch.py` on it, the same script you can run, and shows
   the maintainer what it finds. This is advice: it never blocks a patch. Nothing applies your patch or runs its code at this step, and
   no result is posted for you. An automatic run of the tests in a sandbox is planned and does not exist yet, so please run them yourself
   and say so in the patch.
4. **A maintainer reads it.** The maintainers of the areas it touches are found from [`MAINTAINERS`](../../MAINTAINERS). They release it
   to the public archive and review it. They reply in the archive: a question, a request for a change, an `Acked-by:` or a
   `Reviewed-by:`, or a decline with the reason. Each answer also says where the series now stands.
5. **You answer and send a new version** if asked: `[PATCH v2]`, with what changed since the last version written under the `---`
   line. Steps 2 to 4 repeat for it.
6. **A maintainer applies it** on GAL VC when it is right, keeping your authorship and your `Signed-off-by:`, adding the trailers it
   earned, and recording the series' archive address in a `Link:` trailer. If `main` has moved since you wrote it, that is their work, not yours: only a
   conflict comes back to you.
7. **It joins `main`.** Just before `main` moves, `make check` runs on exactly that commit, in a sandbox without network or keys. If a
   check fails, `main` stays where it is. A read-only mirror then carries `main` to GitHub. You see your commit there and your reply
   thread in the archive.

How long it takes depends on the maintainers' time. The archive (https://patches.gal.run/) says where your series stands: waiting for a
maintainer, answered, changes asked, accepted with its commit, declined, withdrawn or removed. A new version waits again. To hear of a new
message, follow the archive in a feed reader: https://patches.gal.run/feed.atom
