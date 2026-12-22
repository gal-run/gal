#!/usr/bin/env python3
"""Repeats question E006's live measurement (M16) with this library's gate in place of the study's reference code.
Same prompts, model, tools and counting: only the program that writes the settings and answers the hook changes.

  cargo build --example gate
  python3 -I scripts/live.py --out OUT.json --work NEW_FOLDER --reps 5 --configs none,release-gate
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
CRATE = HERE.parents[1]
GATE = CRATE / "target/debug/examples/gate"

if sys.argv[1:2] == ["compile"]:  # the call the study's script makes to its reference code
    sys.exit(subprocess.run([str(GATE), "settings", *sys.argv[2:4]]).returncode)

sys.path.insert(0, str(CRATE.parents[2] / "research/agent-configuration/scripts"))
import live_release  # noqa: E402

live_release.REF = HERE
sys.exit(live_release.main())
