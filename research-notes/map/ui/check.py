from pathlib import Path
import csv
import os
import sys
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve()
shots = Path(sys.argv[2]).resolve()
shots.mkdir(exist_ok=True, parents=True)
items = list(csv.DictReader((root / "coverage.csv").open()))
path = root / "evidence-map.html"
with sync_playwright() as test:
    browser = test.chromium.launch(
        executable_path=os.environ.get("CHROME_BIN", "/usr/bin/google-chrome"),
        headless=True,
        args=[
            "--disable-background-networking",
            "--disable-extensions",
            "--no-first-run",
        ],
    )
    for theme, w, h in [
        ("light", 1080, 940),
        ("dark", 380, 895),
        ("light", 320, 740),
        ("dark", 768, 960),
    ]:
        page = browser.new_page(viewport=dict(width=w, height=h), color_scheme=theme)
        urls = []
        errors = []
        page.on(
            "request",
            lambda req: urls.append(req.url) if req.url.startswith("http") else None,
        )
        page.on("pageerror", lambda error: errors.append(error.message))
        page.set_default_timeout(3000)
        page.goto(path.resolve().as_uri())
        page.evaluate("document.fonts.ready")
        assert not urls and not errors
        assert page.locator("h1").count() == 1 and page.locator(
            "#results li"
        ).count() == len(items)
        assert page.evaluate("document.documentElement.scrollWidth") <= w
        page.screenshot(path=shots / f"{w}-map.png")
        page.keyboard.press("Tab")
        assert page.evaluate("document.activeElement.className") == "skip"
        assert page.locator("#work .prlink").count() == sum(
            str(r["number"])
            in (
                "88",
                "109",
                "133",
                "159",
                "279",
                "374",
                "421",
                "433",
                "437",
                "447",
                "455",
                "499",
                "648",
            )
            for r in items
        )
        for scope, boundary in (("used", 10), ("all", 70)):
            page.locator(f'[data-scope="{scope}"]').click()
            for level in (0, boundary - 1, boundary, 100, 25):
                page.locator("#geo-range").fill(str(level))
                assert page.locator("#geo-result").inner_text() == (
                    "Both paths fit"
                    if level >= boundary
                    else f"Need at least {boundary} µs"
                )
                assert (page.locator("#geometry .tick.miss").count() == 0) == (
                    level >= boundary
                )
                assert page.evaluate("document.documentElement.scrollWidth") <= w
            page.locator("#geometry").screenshot(
                path=shots / f"{w}-geometry-{scope}.png"
            )
        for option, pct in (("before", "46.8%"), ("after", "15.1%")):
            page.locator(f'[data-sample="{option}"]').click()
            assert page.locator("#count-share").inner_text() == pct
            assert page.evaluate("document.documentElement.scrollWidth") <= w
        page.locator("#selection").screenshot(path=shots / f"{w}-selection.png")
        page.locator("#nw-method summary").click()
        for variant, wins, baseline, changed, arrows in [
            (
                "own",
                2,
                "0.369451",
                "0.368972",
                ["++−+−++++", "+++++++++", "+++++++++", "−−+++−++−"],
            ),
            (
                "paired",
                1,
                "0.373167",
                "0.373233",
                ["−−−−−−−−+", "+++++++−−", "+++++++++", "−−−−−−−−−"],
            ),
        ]:
            page.locator(f'button[data-nw="{variant}"]').click()
            assert page.locator("#nw-win").inner_text() == f"{wins} of 4 pairs improved"
            assert (
                f"from {baseline} to {changed}" in page.locator("#nw-avg").inner_text()
            )
            assert page.locator("#nw-bars .nw-up").count() == wins
            cells = page.locator("#nw-slope span").all_text_contents()
            assert len(cells) == 50
            assert [
                "".join(cells[k * 10 + 1 : k * 10 + 10]) for k in (1, 2, 3, 4)
            ] == arrows
            assert page.evaluate("document.documentElement.scrollWidth") <= w
        page.locator("#norway").screenshot(path=shots / f"{w}-norway.png")
        page.locator("#nw-method summary").click()
        for name, value in [
            ("old", "25.50 ms"),
            ("all", "44.15 ms"),
            ("clean", "42.14 ms"),
        ]:
            page.locator(f'[data-test="{name}"]').click()
            assert page.locator(".key strong").inner_text() == value
            assert page.evaluate("document.documentElement.scrollWidth") <= w
        for key, values in [
            ("bars", (10, 13, 18)),
            ("stretch", (4, 10, 12)),
            ("ends", (8, 11, 16)),
        ]:
            page.locator("#clockmodel").select_option(key)
            for name, limit in zip(("279", "283", "all"), values):
                page.locator(f'button[data-clock="{name}"]').click()
                assert page.locator("#limit").inner_text() == str(limit)
                assert (
                    page.locator("#clockline").get_attribute("aria-label")
                    == f"Model ceiling {limit}, minimum 15"
                )
                assert page.evaluate("document.documentElement.scrollWidth") <= w
        if w == 1080:
            page.locator("#feasibility").evaluate("(element)=>element.scrollIntoView()")
            page.screenshot(path=shots / f"{w}-timing.png")
        for choice, baseline, update, last in [
            ("row", "85.45", "85.06", "76.74"),
            ("full", "64.90", "64.61", "54.37"),
            ("day", "231.91", "230.45", "174.72"),
        ]:
            page.locator(f'button[data-share="{choice}"]').click()
            assert page.locator("#pacific .score strong").all_text_contents() == [
                x + " ms" for x in (baseline, update, last)
            ]
            assert page.evaluate("document.documentElement.scrollWidth") <= w
        page.locator("#pacific").screenshot(path=shots / f"{w}-pacific.png")
        page.locator("button[data-key=S05]").click()
        visible = page.locator("#results li:visible")
        assert visible.count() == sum("S05" in r["families"].split() for r in items)
        page.screenshot(path=shots / f"{w}-list.png")
        page.locator("#query").fill("zzzzzzquux")
        assert (
            not visible.count() and "No matches" in page.locator("#found").inner_text()
        )
        page.locator("#reset").click()
        assert visible.count() == len(items)
        page.locator("#query").fill("#109")
        assert visible.count() == 1
        page.locator("#reset").click()
        page.locator("#state").select_option("merged")
        assert visible.count() == sum(r["status"] == "merged" for r in items)
        page.locator("#state").select_option("")
        page.locator("#source").select_option("S07")
        assert visible.count() == sum("S07" in r["families"].split() for r in items)
        assert page.evaluate("document.documentElement.scrollWidth") <= w
        assert page.locator('#results a[href$="/133"]').count() == 1
        assert not urls and not errors
        print(w, theme, "passed controls, count, offline, overflow and keyboard checks")
        page.close()
    browser.close()
