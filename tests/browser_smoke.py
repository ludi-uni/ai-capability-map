"""Offline browser regression test of the exact generated publication artifact."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect


def run(path):
    url = path.resolve().as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            for width, height, scheme in [(1280, 900, "light"), (375, 812, "dark")]:
                context = browser.new_context(viewport={"width": width, "height": height},
                                              color_scheme=scheme, offline=True)
                try:
                    page = context.new_page()
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.goto(url)
                    cards = page.locator("#results article")
                    expect(cards.first).to_be_visible()
                    expect(page.locator("#categories button").first).to_be_visible()
                    for item in page.locator("nav button").all():
                        foreground, background = item.evaluate(
                            "el => [getComputedStyle(el).color, getComputedStyle(el).backgroundColor]")
                        assert foreground != background, (item.inner_text(), foreground, background)
                    data = json.loads(page.locator("#catalog").text_content())
                    mapped = next(row for row in data if row["matches"])
                    capability = mapped["capability"]
                    tool = mapped["matches"][0]["enabler"]
                    cid = capability["id"]
                    tid = tool["id"]

                    page.locator('[data-view="capabilities"]').click()
                    expect(page.locator("#heading")).to_have_text("能力一覧")
                    expect(cards.first).to_be_visible()
                    category = page.locator("#categories button").first
                    category.click()
                    expect(category).to_have_attribute("aria-pressed", "true")
                    expect(cards.first).to_be_visible()
                    page.locator("#reset").click()
                    expect(category).to_have_attribute("aria-pressed", "false")
                    if len(data) > 24:
                        expect(cards).to_have_count(24)
                        details = cards.locator(".pair details").first
                        has_details = details.count() > 0
                        if has_details:
                            details.locator("summary").click()
                        page.locator("#more").press("Enter")
                        expect(cards).to_have_count(min(48, len(data)))
                        expect(cards.nth(24)).to_be_focused()
                        if has_details:
                            expect(details).to_have_attribute("open", "", timeout=1000)
                        for _ in range(48, len(data), 24):
                            page.locator("#more").click()
                        expect(page.locator("#more")).to_be_hidden()
                        expect(cards).to_have_count(len(data))
                        ids = cards.locator(":scope > small:first-of-type").all_text_contents()
                        assert {value.split(" · ")[0] for value in ids} == {
                            row["capability"]["id"] for row in data
                        }, "Progressive results skipped or repeated a capability"

                    for query, ids in (
                        ("PDF", ["C02.document-ingestion", "C11.text-recognition"]),
                        ("OCR", ["C11.text-recognition"]),
                        ("ベクトル検索", ["C02.semantic-search"]),
                        ("埋め込み", ["C02.semantic-search"]),
                        ("vector", ["C02.semantic-search"]),
                        ("vector search", ["C02.semantic-search"]),
                        ("vector-search", ["C02.semantic-search"]),
                        ("Qdrant ベクトル検索", ["C02.semantic-search"]),
                        ("Playwright", ["C10.browser-operation"]),
                    ):
                        page.locator("#query").fill(query)
                        for expected in ids:
                            expect(cards.filter(has=page.locator("small", has_text=expected)).first).to_be_visible()
                    page.locator("#query").fill("no-such-capability-9f44")
                    expect(cards).to_have_count(0)
                    page.locator("#results button").click()
                    expect(cards.first).to_be_visible()
                    page.locator("#query").fill(cid)
                    expect(cards.first.locator("h3").first).to_have_text(capability["name"]["ja"])
                    page.locator("#advanced summary").click()
                    page.locator("#support").select_option("E0")
                    expect(cards.first).to_be_visible()
                    page.locator("#reset").click()
                    page.locator("#query").fill(cid)
                    cards.first.locator(".item-actions a").click()
                    expect(cards).to_have_count(1)
                    expect(page.locator("#count")).to_contain_text("個別表示")
                    record_url = page.url
                    page.locator(".skip").press("Enter")
                    expect(page.locator("#main-content")).to_be_focused()
                    assert page.url == record_url, (page.url, record_url)
                    details = cards.first.locator(".pair details").first
                    details.locator("summary").click()
                    expect(details).to_have_attribute("open", "")
                    expect(details.get_by_text("AIからの使いやすさ", exact=True)).to_be_visible()
                    expect(details.locator("pre")).to_have_count(0)
                    expect(details.locator('a[href^="http"]').first).to_be_visible()

                    cards.first.locator(".pair > a").first.click()
                    expect(page.locator("#heading")).to_have_text("ツール一覧")
                    expect(cards).to_have_count(1)
                    expect(cards.first.locator("h3").first).to_have_text(tool["name"]["ja"])
                    page.reload()
                    expect(cards).to_have_count(1)
                    expect(cards.first.locator("small").first).to_contain_text(tid)
                    page.go_back()
                    expect(page.locator("#heading")).to_have_text("能力一覧")
                    expect(cards).to_have_count(1)
                    page.go_forward()
                    expect(page.locator("#heading")).to_have_text("ツール一覧")

                    page.locator("#query").fill("ベクトル検索 Qdrant")
                    qdrant = cards.filter(has=page.locator("small", has_text="enabler.qdrant.qdrant"))
                    expect(qdrant.locator(".pair > a").first).to_contain_text("C02.semantic-search")
                    page.locator("#query").fill("Git 差分")
                    git = cards.filter(has=page.locator("small", has_text="enabler.git.git"))
                    expect(git.locator(".pair > a")).to_have_count(1)
                    expect(git.locator(".pair > a")).to_contain_text("C19.diff-retrieval")
                    page.locator("#query").fill("C19.diff-retrieval C19.version-control")
                    expect(git).to_have_count(0)

                    page.locator('[data-view="guide"]').click()
                    expect(page.locator("#guide")).to_be_visible()
                    expect(page.locator("#listing")).to_be_hidden()
                    expect(page.locator("#guide")).to_contain_text("E5 再現確認")
                    page.locator('[data-view="home"]').click()
                    expect(cards.first).to_be_visible()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Horizontal overflow"
                    assert not errors, errors
                    print(f"PASS: {width}x{height} {scheme}")
                finally:
                    context.close()
        finally:
            browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("html", type=Path)
    run(parser.parse_args().html)
