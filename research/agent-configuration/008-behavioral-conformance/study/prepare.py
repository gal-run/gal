"""Build a dedicated Linux loader lab from the measured dependency versions. No model client calls."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collect as C

ENV = C.HERE/"environment"
SAMPLE = "https://raw.githubusercontent.com/pypa/sampleproject/621e4974ca25ce531773def586ba3ed8e736b3fc/src/sample/simple.py"
SDIST = "4c43c61384f257660007acd271a5d8e4abe9be0b069c418d091f7299e080ca9d"
MODULE = "babd060ea8d5c2ba84f533fc42881fd1e04880f3a15112a4bcaee888d398a242"


def fetch(url, expected):
    with urlopen(url, timeout=90) as response:
        data = response.read()
    assert hashlib.sha256(data).hexdigest() == expected
    return data


def build(lab):
    assert __debug__ and sys.version_info[:2] == (3, 12)
    os.umask(0o077)
    lab.mkdir(parents=True, exist_ok=True)
    assert not list(lab.iterdir())
    home = lab/"homes"
    home.mkdir()
    env = {"PATH": os.environ["PATH"], "HOME": str(home), "LANG": "C.UTF-8", "CI": "true"}
    def run(cmd, folder=lab):
        subprocess.run(cmd, cwd=folder, env=env, stdin=subprocess.DEVNULL, check=True)
    (lab/"simple.py").write_bytes(fetch(SAMPLE, C.L.SOURCE))
    node = lab/"node"
    node.mkdir()
    lock = json.loads((ENV/"npm-lock.json").read_text())
    for path, package in lock["packages"].items():
        if path:
            assert package["resolved"].startswith("https://registry.npmjs.org/")
            assert package["integrity"].startswith("sha512-")
    root = lock["packages"][""] | {"private": True}
    (node/"package.json").write_text(json.dumps(root))
    shutil.copyfile(ENV/"npm-lock.json", node/"package-lock.json")
    run(["npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund",
         "--registry=https://registry.npmjs.org/"], node)
    for package in ("kimi-cli", "mistral-vibe", "openhands-sdk"):
        root = lab/("packages-"+package)
        run(["uv", "pip", "install", "--no-config", "--no-deps", "--require-hashes",
             "--only-binary=:all:", "--index-url", "https://pypi.org/simple", "--python", sys.executable,
             "--target", str(root), "-r", str(ENV/(package+".txt"))])
    # This dependency has no wheel. Read just the pinned module, without running a build script.
    with urlopen("https://pypi.org/pypi/ripgrepy/2.2.0/json", timeout=30) as r:
        entry, = [d for d in json.load(r)["urls"] if d["digests"]["sha256"] == SDIST]
    assert entry["url"].startswith("https://files.pythonhosted.org/")
    with tarfile.open(fileobj=io.BytesIO(fetch(entry["url"], SDIST)), mode="r:gz") as t:
        item, = [m for m in t.getmembers() if m.name.endswith("/ripgrepy/__init__.py") and m.isfile()]
        body = t.extractfile(item).read()
    assert hashlib.sha256(body).hexdigest() == MODULE
    target = lab/"packages-kimi-cli"/"ripgrepy"
    target.mkdir()
    (target/"__init__.py").write_bytes(body)
    for path, digest in C.DIGESTS.items():
        assert C.digest(lab/path) == digest, path
    print("All seven pinned probe inputs verified.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--download", required=True, type=Path, help="an empty lab directory")
    build(p.parse_args().download.resolve())
