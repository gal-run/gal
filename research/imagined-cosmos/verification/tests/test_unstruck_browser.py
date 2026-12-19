"""Exercise both film entry points, both votes, audition, replays and a narrow-screen viewer."""

import argparse
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
import zipfile
import re
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        super().end_headers()

    def send_head(self):
        self.remaining = None
        value = self.headers.get("Range", "")
        if not value:
            return super().send_head()
        path = Path(self.translate_path(self.path))
        m = re.fullmatch(r"bytes=(\d+)-(\d*)", value)
        if not path.is_file() or not m:
            return super().send_head()
        size = path.stat().st_size
        start = int(m[1])
        end = min(size - 1, int(m[2])) if m[2] else size - 1
        if start > end:
            self.send_error(416, "Range unavailable")
            return None
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        file = path.open("rb")
        file.seek(start)
        self.remaining = end - start + 1
        return file

    def copyfile(self, source, target):
        try:
            if self.remaining is None:
                super().copyfile(source, target)
                return
            while self.remaining:
                part = source.read(min(65536, self.remaining))
                if not part:
                    break
                target.write(part)
                self.remaining -= len(part)
        except (BrokenPipeError, ConnectionResetError):
            pass


@contextmanager
def server(public):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(public)))
    thread = Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{srv.server_port}/"
    finally:
        srv.shutdown()
        thread.join()
        srv.server_close()


def wait_time(p, t):
    p.wait_for_function(
        "t => {const v=document.querySelector('video');return !v.paused&&v.currentTime>t;}",
        arg=t,
        timeout=15000,
    )


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("public", type=Path)
    a.add_argument("output", type=Path)
    a.add_argument("--portable", type=Path)
    args = a.parse_args()
    with server(args.public.resolve()) as url, sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.environ.get("FILM_CHROMIUM"),
            args=[
                "--no-sandbox",
                "--autoplay-policy=no-user-gesture-required",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
            ],
        )
        desktop = browser.new_page(viewport={"width": 1472, "height": 930})
        errors = []
        desktop.on("pageerror", lambda e: errors.append(str(e)))
        desktop.goto(url + "observed-universe-film.html", wait_until="domcontentloaded")
        desktop.locator('a[href="unstruck-bell.html"]').click()
        v = desktop.locator("#film")
        desktop.wait_for_function("document.querySelector('video').videoWidth===3840")
        desktop.locator("#blind").click()
        wait_time(desktop, 0.12)
        assert not v.evaluate("v=>v.muted")
        # Attempt to skip to the reveal. The uncast first vote must interpose before the names are visible.
        desktop.locator("#chapters").select_option("124")
        desktop.wait_for_selector("#gate:not([hidden])")
        assert "first choice" in desktop.locator("#gate-kicker").inner_text().lower()
        assert abs(v.evaluate("v=>v.currentTime") - 55) < 0.25
        desktop.locator("#gateListen").click()
        desktop.wait_for_function(
            "document.querySelector('#gate-listening').textContent.includes('220')"
        )
        desktop.locator('[data-answer="A"]').click()
        wait_time(desktop, 55.01)
        desktop.locator("#chapters").select_option("124")
        desktop.wait_for_selector("#gate:not([hidden])")
        assert "second choice" in desktop.locator("#gate-kicker").inner_text().lower()
        desktop.locator('[data-answer="open"]').click()
        wait_time(desktop, 116.01)
        assert (
            "Universe A" in desktop.locator("#history").inner_text()
            and "Too close to tell" in desktop.locator("#history").inner_text()
        )
        desktop.locator("#chapters").select_option("124")
        wait_time(desktop, 124.1)
        v.evaluate("v=>{v.currentTime=139.2;}")
        desktop.wait_for_function(
            "document.querySelector('video').ended", timeout=15000
        )
        assert desktop.locator("#lab").is_visible()
        desktop.wait_for_function(
            "document.querySelector('#fieldA').naturalWidth===3840 && document.querySelector('#fieldB').naturalHeight===2160"
        )
        desktop.locator("#wipe").focus()
        desktop.keyboard.press("ArrowRight")
        assert desktop.locator("#wipe").input_value() == "51"
        for selected, msg in (
            ("0.733", "inside both"),
            ("0.690", "range for B"),
            ("0.805", "outside both"),
        ):
            field = desktop.locator("#trial")
            field.focus()
            field.press("Home")
            for _ in range(round((float(selected) - 0.645) * 1000)):
                field.press("ArrowRight")
            assert abs(float(field.input_value()) - float(selected)) < 0.00001
            assert msg in desktop.locator("#trial-result").inner_text()
        desktop.locator("#precision").select_option("0.025")
        assert "range for A" in desktop.locator("#trial-result").inner_text()
        desktop.locator("#listen-z").select_option("growth")
        desktop.locator('.soundrow [data-tone="both"]').click()
        desktop.wait_for_function(
            "document.querySelector('#hearing').textContent.includes('both')"
        )
        desktop.locator("#quiet").click()
        assert desktop.locator("#hearing").inner_text() == ""
        desktop.locator("#watch").click()
        wait_time(desktop, 0.15)
        desktop.locator("#chapters").select_option("113")
        wait_time(desktop, 113.08)
        assert desktop.locator("#gate").is_hidden()
        assert (
            desktop.locator("#film").evaluate(
                "v=>v.getVideoPlaybackQuality().totalVideoFrames"
            )
            > 6
        )
        assert desktop.locator('track[kind="captions"]').count() == 1
        mobile = browser.new_page(
            viewport={"width": 320, "height": 720},
            is_mobile=True,
            has_touch=True,
            device_scale_factor=1,
        )
        mobile.on("pageerror", lambda e: errors.append(str(e)))
        mobile.emulate_media(reduced_motion="reduce")
        mobile.goto(url + "unstruck-bell.html", wait_until="domcontentloaded")
        mobile.wait_for_function("document.querySelector('video').videoWidth===1280")
        mobile.locator("#blind").tap()
        wait_time(mobile, 0.13)
        mobile.locator("#chapters").select_option("58")
        mobile.wait_for_selector("#gate:not([hidden])")
        assert mobile.evaluate("document.documentElement.scrollWidth<=innerWidth")
        mobile.locator('[data-answer="B"]').tap()
        wait_time(mobile, 55.05)
        mobile.locator("#chapters").select_option("124")
        mobile.wait_for_selector("#gate:not([hidden])")
        mobile.locator('[data-answer="A"]').tap()
        wait_time(mobile, 116.08)
        mobile.locator("#labLink").tap()
        assert mobile.evaluate("document.documentElement.scrollWidth<=innerWidth")
        mobile.screenshot(path=str(args.output / "mobile-screen.png"), full_page=True)
        assert not errors, errors
        if args.portable:
            from tempfile import TemporaryDirectory

            with TemporaryDirectory(prefix="cosmos-offline-") as folder:
                target = Path(folder)
                with zipfile.ZipFile(args.portable) as bundle:
                    for member in bundle.namelist():
                        if Path(member).name != member:
                            raise ValueError(member)
                    bundle.extractall(target)
                offline = browser.new_context(
                    offline=True, viewport={"width": 1320, "height": 900}
                )
                tab = offline.new_page()
                tab.goto(
                    (target / "unstruck-bell.html").as_uri(),
                    wait_until="domcontentloaded",
                )
                tab.locator("#blind").click()
                wait_time(tab, 0.12)
                tab.locator("#chapters").select_option("124")
                tab.wait_for_selector("#gate:not([hidden])")
                tab.locator('[data-answer="open"]').click()
                wait_time(tab, 55.02)
                tab.locator("#chapters").select_option("124")
                tab.wait_for_selector("#gate:not([hidden])")
                tab.locator('[data-answer="B"]').click()
                wait_time(tab, 116.02)
                tab.locator("#labLink").click()
                tab.wait_for_function(
                    "document.querySelector('#fieldA').naturalWidth===3840"
                )
                tab.locator("video").evaluate("v=>{v.textTracks[0].mode='showing'}")
                tab.wait_for_function(
                    "document.querySelector('video').textTracks[0].cues?.length===32"
                )
                print(
                    "OFFLINE both votes, 3840-pixel matter, 32 native caption cues and sound available from the extracted ZIP without network."
                )
                offline.close()
        desktop.close()
        mobile.close()
        browser.close()
    print(
        "BROWSER native UHD + narrow-screen 720p, 2 gates, revise, replay, seek, audio, swipe keyboard, caption track, four predictive outcomes, 320 px reduced-motion layout."
    )


if __name__ == "__main__":
    main()
