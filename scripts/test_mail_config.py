"""Checks the mail host's Postfix configuration (infra/mail) against the code it feeds and the MAINTAINERS file it names.

Run: python3 -I scripts/test_mail_config.py. Postfix itself is not needed: the file is read as key = value lines, with continuation lines joined.
"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import intake_message  # noqa: E402


def read_conf(path):
    """Postfix main.cf: `key = value`, `#` comments, a line that starts with whitespace continues the one before."""
    conf, last = {}, None
    for line in open(path, encoding="utf-8").read().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t" and last:
            conf[last] += " " + line.strip()
            continue
        key, _, value = line.partition("=")
        last = key.strip()
        conf[last] = value.strip()
    return conf


def read_vmailbox(path):
    rows = []
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            rows.append(line.split())
    return rows


def list_address():
    """The patch list's address, as MAINTAINERS names it: the L: line that is not the security list."""
    found = set()
    for line in open(os.path.join(ROOT, "MAINTAINERS"), encoding="utf-8").read().splitlines():
        m = re.match(r"L:\s+(\S+@lists\.\S+)\s*$", line)
        if m:
            found.add(m.group(1))
    return found


class MailConfig(unittest.TestCase):
    def setUp(self):
        self.conf = read_conf(os.path.join(ROOT, "infra", "mail", "main.cf"))
        self.vbox = read_vmailbox(os.path.join(ROOT, "infra", "mail", "vmailbox"))

    def test_the_host_accepts_mail_for_the_lists_domain_and_no_other(self):
        addresses = list_address()
        self.assertEqual(len(addresses), 1, "MAINTAINERS must name exactly one list address on the lists domain")
        domain = addresses.copy().pop().split("@")[1]
        self.assertEqual(self.conf["virtual_mailbox_domains"], domain)
        self.assertEqual(self.conf["mydestination"], "", "no local domain: nothing is delivered to system accounts")

    def test_exactly_one_recipient_and_it_is_the_one_in_maintainers(self):
        self.assertEqual(len(self.vbox), 1, "the list has one recipient")
        recipient, destination = self.vbox[0]
        self.assertEqual({recipient}, list_address())
        self.assertTrue(destination.endswith("/"), "a trailing slash makes the destination a Maildir")

    def test_the_host_never_relays(self):
        self.assertEqual(self.conf["smtpd_relay_restrictions"], "reject_unauth_destination")
        self.assertEqual(self.conf["smtpd_recipient_restrictions"], "reject_unauth_destination")
        self.assertEqual(self.conf["mynetworks"], "127.0.0.0/8", "only the host itself is trusted")
        for key in ("smtpd_relay_restrictions", "smtpd_recipient_restrictions"):
            self.assertNotIn("permit", self.conf[key])

    def test_an_unknown_recipient_is_refused_while_the_sender_is_connected(self):
        self.assertEqual(self.conf["smtpd_reject_unlisted_recipient"], "yes")
        self.assertEqual(self.conf["local_recipient_maps"], "")

    def test_the_size_limit_is_the_intakes_own(self):
        self.assertEqual(int(self.conf["message_size_limit"]), intake_message.LIMITS["bytes"])

    def test_the_host_sends_no_mail(self):
        self.assertEqual(self.conf["relayhost"], "")
        self.assertTrue(self.conf["default_transport"].startswith("error:"))

    def test_the_banner_names_no_software_or_version(self):
        self.assertNotIn("mail_name", self.conf["smtpd_banner"])
        self.assertNotIn("mail_version", self.conf["smtpd_banner"])

    def test_delivery_is_by_an_unprivileged_user(self):
        floor = int(self.conf["virtual_minimum_uid"])
        for key in ("virtual_uid_maps", "virtual_gid_maps"):
            kind, _, number = self.conf[key].partition(":")
            self.assertEqual(kind, "static")
            self.assertGreaterEqual(int(number), floor)
        self.assertGreater(floor, 0)

    def test_the_maildir_is_bounded(self):
        self.assertGreater(int(self.conf["virtual_mailbox_limit"]), 0, "0 would mean no limit")

    def test_encryption_is_offered_and_old_protocols_are_refused(self):
        self.assertEqual(self.conf["smtpd_tls_security_level"], "may")
        self.assertIn(">=TLSv1.2", self.conf["smtpd_tls_protocols"])

    def test_a_connection_must_say_hello_first_and_may_not_probe_addresses(self):
        self.assertEqual(self.conf["smtpd_helo_required"], "yes")
        self.assertEqual(self.conf["disable_vrfy_command"], "yes")


if __name__ == "__main__":
    unittest.main()
