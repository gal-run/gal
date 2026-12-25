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

## Set up your mail account, once

`git send-email` sends through your own mail account. For Gmail:

```sh
git config --global sendemail.smtpServer smtp.gmail.com
git config --global sendemail.smtpServerPort 465
git config --global sendemail.smtpEncryption ssl
git config --global sendemail.smtpUser you@gmail.com
```

Gmail does not take your usual password here. Make an [app password](https://myaccount.google.com/apppasswords), which needs two-step verification on
your account, and type it when git asks. [git's manual](https://git-scm.com/docs/git-send-email#_examples_of_smtp_servers) has Outlook and other ways.

## Send them

```sh
git send-email --to patches@lists.gal.run outgoing/*.patch
```

A new version goes as a reply to the first message of the earlier one, so the archive keeps one thread. `git send-email` showed that message's
`Message-ID` when it sent it, and your sent mail has it too:

```sh
git send-email --to patches@lists.gal.run --in-reply-to '<message-id-of-your-first-mail>' outgoing/v2-*.patch
```

With a mail client instead, paste each patch into the body as plain text, set the subject to the one in the file, and turn off HTML,
signatures, wrapping and "smart" quotes. Do not attach the patch. Send a test to yourself and apply it with `git am` to see that it
survived.

## Afterwards

A few minutes after you send it, https://patches.gal.run/arrivals.html has a line for each mail: when it came, and that it waits for a maintainer, or why it was refused. It shows
no name and no subject. If a mail is not there, it did not reach us, and your own mail service may have told you why.

Your series appears in the public archive (https://patches.gal.run/; the whole record also clones with `git clone https://patches.gal.run/list.git`) once a maintainer has released it, with the name and address you sent it under, and replies appear there. The record is never rewritten to remove a message; a maintainer can add a note that one was withdrawn. Send from an address you are willing to see published. Nothing is mailed back to you, so
look at the archive: it says where your series stands, and its feed (https://patches.gal.run/feed.atom) tells you of an answer. If a week passes with nothing, that is normal; if a month does, write one short reply under your own series, asking
whether it was seen.
