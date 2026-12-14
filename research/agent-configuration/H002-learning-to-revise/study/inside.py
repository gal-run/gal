"""Runs only inside a disposable test namespace. No benchmark-provided shell scripts."""
from __future__ import annotations

import json
import os
from pathlib import Path
import resource
import runpy
import socket
import sys
import unittest

assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert not os.path.exists("/home") and not os.path.exists("/root")
assert [i for i, _ in socket.if_nameindex()] == [1]
assert set(os.listdir("/")) <= {"py", "repo", "tmp", "proc", "dev", "lib", "lib64", "usr", "libs", "run.py"}
assert all(os.statvfs(p).f_flag & os.ST_RDONLY for p in ["/repo", "/libs", "/run.py", "/py"])
for kind, limit in [
    (resource.RLIMIT_CORE, 0), (resource.RLIMIT_CPU, 22), (resource.RLIMIT_NPROC, 0),
    (resource.RLIMIT_NOFILE, 256), (resource.RLIMIT_FSIZE, 15_000_000), (resource.RLIMIT_AS, 2_400_000_000),
]:
    resource.setrlimit(kind, (limit, limit))
input_data = json.load(sys.stdin)
tests = input_data["tests"]
project = input_data["project"]
sys.path[:0] = ["/repo/src", "/repo", "/libs"]
if project == "django":
    sys.path.insert(0, "/repo/tests")
print("H2_NAMESPACE_READY", flush=True)

# Structured actual outcomes from the test framework, including setup/teardown failures.
def report(case, status, why=""):
    print("\nH2_RESULT " + json.dumps([case, status, str(why)[-750:]], ensure_ascii=True), flush=True)


def django():
    import subprocess
    real = subprocess.run
    def metadata(*args, **kwargs):
        if args and (args[0] == "git log --pretty=format:%ct --quiet -1 HEAD" or
                     (isinstance(args[0], list) and args[0][:2] == ["git", "log"])):
            return subprocess.CompletedProcess(args[0], 1, "", "")
        return real(*args, **kwargs)
    subprocess.run = metadata
    from django.test.runner import DiscoverRunner
    subprocess.run = real
    import traceback
    class Record(unittest.TextTestResult):
        def addSuccess(self, test):
            report(test.id(), "passed")
            super().addSuccess(test)

        def addError(self, test, err):
            report(test.id(), "error", "".join(traceback.format_exception_only(err[0], err[1])))
            super().addError(test, err)

        def addFailure(self, test, err):
            report(test.id(), "failed", "".join(traceback.format_exception_only(err[0], err[1])))
            super().addFailure(test, err)

        def addSkip(self, test, why):
            report(test.id(), "skipped")
            super().addSkip(test, why)

    class Runner(unittest.TextTestRunner):
        resultclass = Record
    DiscoverRunner.test_runner = Runner
    # Older releases define their own result class if timings or debugging are requested.
    DiscoverRunner.get_resultclass = lambda self: Record
    os.chdir("/repo/tests")
    sys.argv = ["runtests.py", "--parallel=1", "--verbosity=0", "--settings=test_sqlite", *tests]
    runpy.run_path("/repo/tests/runtests.py", run_name="__main__")


def suite():
    if project == "seaborn":
        # Font discovery delays a progress warning on a thread. No threads are allowed here.
        import threading
        from unittest.mock import patch
        with patch.object(threading.Timer, "start", lambda timer: None):
            import matplotlib.font_manager
    import pytest

    class Events:
        def pytest_collection_modifyitems(self, items):
            items[:] = [item for item in items if item.nodeid in tests]

        def pytest_runtest_logreport(self, report):
            if report.when == "call" or not report.passed:
                outcome = "error" if report.when != "call" and report.failed else report.outcome
                why = report.longreprtext if report.failed else ""
                globals()["report"](report.nodeid, outcome, why)

    # Do not read addopts or autoload external plugins. Sphinx fixtures need the conftest in its own snapshot.
    paths = list(dict.fromkeys(name.split("::", 1)[0] for name in tests))
    flags = ["--assert=plain", "-p", "pytester"] if project == "pytest" else []
    code = pytest.main(["-q", "--disable-warnings", "-p", "no:cacheprovider", "-o", "addopts=",
                        "-o", "filterwarnings=", "--tb=short", *flags, *paths], plugins=[Events()])
    raise SystemExit(int(code))


if project == "django":
    django()
else:
    suite()
