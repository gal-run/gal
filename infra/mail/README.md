# The patch list's mail host: server configuration

`main.cf` and `vmailbox` are the Postfix configuration of the host that receives mail for `patches@lists.gal.run`. The host accepts mail for that one
address, writes each message into a Maildir that `scripts/intake_poll.py` reads, and sends no mail.

Check it: `python3 -I scripts/test_mail_config.py`. The tests read the file as plain `key = value` lines, so Postfix is not needed to run them. They compare the
file with the code and with `MAINTAINERS` (the address, the size limit), and fail when one drifts. What they do not prove: that Postfix accepts the file. That
check, `postfix check` and one delivery of a test message, happens when the host is built.

The host itself (a machine, its address, DNS records, a certificate, a firewall rule, the Maildir's owner) is infrastructure and is made as code, outside this
repository.
