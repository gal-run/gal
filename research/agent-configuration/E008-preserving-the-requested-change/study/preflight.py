"""Retain only the public connectivity pilot fields. The M17 Click prompt is unchanged."""

import argparse
import json
from pathlib import Path


def redact(folder):
    out = []
    for name in ("codex", "claude"):
        raw = json.loads((folder / ("pilot-" + name + ".json")).read_text())
        row = {
            k: raw[k]
            for k in (
                "client",
                "requested",
                "task",
                "sha256",
                "state",
                "unchanged",
                "exit",
                "tool_events",
                "seconds",
                "tokens",
            )
        }
        if "rate" in raw:
            row["quota_event"] = raw["rate"]["status"]
        if "can_parse" in raw:
            row["can_parse"] = raw["can_parse"]
        out.append(row)
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("private", type=Path)
    print(json.dumps(redact(cli.parse_args().private), indent=2, sort_keys=True))
