# Sending a patch

A patch goes to the list as plain-text e-mail: the commit message and the diff, nothing else. Any mail client that can send plain text
and keeps your lines as you wrote them will do, and `git send-email` is the usual tool
(on Debian and Ubuntu, `sudo apt install git-email`).

## Make the patches

Commit on a branch with `git commit -s`. Then, from the root of your clone:

```sh
git format-patch -o outgoing/ origin/main          # one file for each commit since main
git format-patch -o outgoing/ --cover-letter origin/main   # and 0000-cover-letter.patch for a series of more than one
git format-patch -o outgoing/ -v2 origin/main      # the second version of a series
```

For a series of more than one patch, edit the cover letter: the subject says what the series does, the body says why and gives the
whole picture. Each patch still stands on its own description.

## Check them

```sh
python3 -I scripts/check_patch.py outgoing/*.patch
python3 -I scripts/get_maintainer.py --diff outgoing/0001-*.patch
```

Fix every error. A warning is advice. The second command names the areas your change touches; the list is the address for all of them.

## Send them

With `git send-email`, once your mail account is set up (`git config sendemail.smtpServer`, `smtpUser`, `smtpEncryption`):

```sh
git send-email --to patches@lists.gal.run outgoing/*.patch
```

A new version goes as a reply to the first message of the earlier one, so the archive keeps one thread:

```sh
git send-email --to patches@lists.gal.run --in-reply-to '<message-id-of-your-first-mail>' outgoing/*.patch
```

With a mail client instead, paste each patch into the body as plain text, set the subject to the one in the file, and turn off HTML,
signatures, wrapping and "smart" quotes. Do not attach the patch. Send a test to yourself and apply it with `git am` to see that it
survived.

## Afterwards

Your series appears in the public archive (https://patches.gal.run/; the whole record also clones with `git clone https://patches.gal.run/list.git`) once a maintainer has released it, with the name and address you sent it under, and replies appear there. The record is never rewritten to remove a message; a maintainer can add a note that one was withdrawn. Send from an address you are willing to see published. Nothing is mailed back to you, so
look at the archive: it says where your series stands, and its feed (https://patches.gal.run/feed.atom) tells you of an answer. If a week passes with nothing, that is normal; if a month does, write one short reply under your own series, asking
whether it was seen.
