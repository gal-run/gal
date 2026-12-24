"""Replay The Same Note with only the picture or sound, or transcribe its delivered mix."""

import json
import os
from pathlib import Path
import subprocess
import sys
import time


def replay(root, mode, receipt):
    from playwright.sync_api import sync_playwright
    from test_unstruck_browser import server

    with server((root / "public").resolve()) as origin, sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.environ.get("FILM_CHROMIUM"),
            args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"],
        )
        tab = browser.new_page()
        if mode == "picture":
            tab.goto(origin + "same-note.html", wait_until="domcontentloaded")
            tab.locator("#interactive").uncheck()
            target = "video"
            v = tab.locator(target)
            tab.wait_for_function('document.querySelector("video").videoWidth===3840')
            v.evaluate('v=>{v.muted=true;v.textTracks[0].mode="disabled";v.play()}')
        else:
            target = "audio"
            tab.set_content("<audio></audio>")
            v = tab.locator(target)
            v.evaluate("(e,url)=>{e.src=url;e.play()}", origin + "same-note.mp4")
        start = time.monotonic()
        times = []
        for t in range(1, 167, 3):
            tab.wait_for_function(
                "([tag,t])=>document.querySelector(tag).currentTime>=t",
                arg=[target, t],
                timeout=20000,
            )
            state = v.evaluate("v=>[v.currentTime,v.muted,v.playbackRate]")
            assert state[1] == (mode == "picture") and state[2] == 1
            times.append(state[0])
        tab.wait_for_function(
            "tag=>document.querySelector(tag).ended", arg=target, timeout=16000
        )
        elapsed = time.monotonic() - start
        assert elapsed > 160
        browser.close()
        receipt.write_text(
            json.dumps(dict(mode=mode, timestamps=times, elapsed=elapsed), indent=2)
            + "\n"
        )


def transcribe(movie, model, receipt, ff):
    import numpy as np
    from faster_whisper import WhisperModel

    raw = subprocess.check_output(
        [
            ff,
            "-nostdin",
            "-v",
            "error",
            "-i",
            str(movie),
            "-map",
            "0:a",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-f",
            "f32le",
            "pipe:1",
        ],
        stdin=subprocess.DEVNULL,
    )
    recognizer = WhisperModel(
        str(model), device="cpu", compute_type="int8", cpu_threads=3
    )
    segments, _ = recognizer.transcribe(
        np.frombuffer(raw, dtype="<f4").copy(),
        language="en",
        word_timestamps=True,
        beam_size=3,
        vad_filter=False,
    )
    receipt.write_text(
        json.dumps(
            [dict(start=s.start, end=s.end, text=s.text.strip()) for s in segments],
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    mode, root, out = sys.argv[1:4]
    if mode in {"picture", "sound"}:
        replay(Path(root), mode, Path(out))
    elif mode == "transcribe":
        model, ff = sys.argv[4:6]
        transcribe(Path(root) / "public/same-note.mp4", Path(model), Path(out), ff)
    else:
        raise ValueError(mode)
