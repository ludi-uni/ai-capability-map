"""Offline browser regression test of the exact generated publication artifact."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect


def check_catalog_relations(cards, data):
    """Compare expanded content and link directions with the exported records."""
    definitions = cards.evaluate_all("""cards => cards.map(card => {
        const id = new URLSearchParams(card.querySelector(".item-actions a").hash.slice(1)).get("id");
        const panel = card.querySelector("details.definition");
        return [id, panel?.textContent || ""];
    })""")
    rendered = dict(definitions)
    expected = set()
    for row in data:
        record = row["capability"]
        if record["level"] == 2:
            for field in ("inputs", "outputs", "evidence_requirements", "risks"):
                assert record[field] and all(value in rendered[record["id"]] for value in record[field]), (
                    record["id"], field)
        for field, forward, reverse in (
            ("related_ids", "関連先", "関連元（逆引き）"),
            ("requires_ids", "前提となる能力", "この能力を前提とする項目"),
        ):
            for target in record.get(field, []):
                expected.add((record["id"], forward, target))
                expected.add((target, reverse, record["id"]))
    links = cards.locator("details.definition a").evaluate_all("""links => {
        const key = link => new URLSearchParams(link.hash.slice(1)).get("id");
        return links.map(link => [
            key(link.closest("article").querySelector(".item-actions a")),
            link.closest("ul").getAttribute("aria-label"),
            key(link)
        ]);
    }""")
    observed = {tuple(link) for link in links}
    assert observed == expected, (expected - observed, observed - expected)
    assert len(links) == len(observed), "Duplicate capability links"


def check_definition_links(page, cards, data):
    page.locator("#query").fill("C13.test-design")
    definition = cards.first.locator("details.definition")
    expect(definition).to_have_count(1)
    definition.locator("summary").press("Enter")
    record = next(row["capability"] for row in data if row["capability"]["id"] == "C13.test-design")
    for field in ("inputs", "outputs", "evidence_requirements", "risks"):
        for value in record[field]:
            expect(definition).to_contain_text(value)
    expect(definition.get_by_text("関連先", exact=True)).to_be_visible()
    expect(definition.get_by_text("関連元（逆引き）", exact=True)).to_be_visible()
    expect(definition).to_contain_text("実施結果")
    expect(definition).to_contain_text("無条件")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Definition overflow"

    # Follow a recorded relation and navigate back using its reverse reference.
    definition.locator('a[href="#view=capabilities&id=C13.reproducibility"]').click()
    expect(cards).to_have_count(1)
    expect(cards.first.locator("h3").first).to_have_text("再現性検証")
    definition.locator("summary").click()
    reverse = definition.get_by_role("list", name="関連元（逆引き）")
    reverse.locator('a[href="#view=capabilities&id=C13.test-design"]').click()
    expect(cards.first.locator("h3").first).to_have_text("試験設計")
    expect(page.locator("#count")).to_contain_text("個別表示")


def check_relation_cases(page, path):
    # Exercise states absent from the real catalog in a separate, in-memory page.
    def row(key, **fields):
        return {"capability": {"id": key, "name": {"ja": key}, **fields}, "matches": []}

    rows = [
        row("C98.task", related_ids=["C98.note", "C98.missing"], requires_ids=["C98.step"]),
        row("C98.step", requires_ids=["C98.base"]),
        row("C98.base"), row("C98.note"), row("C98.blank", related_ids=[]),
    ]
    html = path.read_text(encoding="utf-8")
    before, marker, rest = html.partition('<script id="catalog" type="application/json">')
    assert marker
    page.set_content(before + marker + json.dumps(rows) + rest[rest.index("</script>"):])
    query = page.locator("#query")
    details = page.locator("#results article details.definition")
    query.fill("C98.task")
    details.locator("summary").click()
    required = details.get_by_role("list", name="前提となる能力", exact=True)
    expect(required.get_by_role("link")).to_have_attribute("href", "#view=capabilities&id=C98.step")
    expect(details).not_to_contain_text("C98.base")
    related = details.get_by_role("list", name="関連先", exact=True)
    expect(related).to_contain_text("C98.missing")
    expect(related.get_by_role("link")).to_have_count(1)
    query.fill("C98.step")
    details.locator("summary").click()
    expect(details.get_by_role("list", name="この能力を前提とする項目")).to_contain_text("C98.task")
    query.fill("C98.note")
    details.locator("summary").click()
    expect(details).to_contain_text("C98.task")
    expect(details).not_to_contain_text("前提")
    query.fill("C98.blank")
    expect(details).to_have_count(0)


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

                    check_catalog_relations(cards, data)
                    check_definition_links(page, cards, data)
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
                        ("情報源 信頼性", ["C01.source-evaluation"]),
                        ("主張 引用", ["C01.provenance-tracing"]),
                        ("実験計画", ["C13.test-design"]),
                        ("再実施 一致", ["C13.reproducibility"]),
                        ("要件定義", ["C03.requirements-extraction", "C03.requirements-structuring"]),
                        ("受け入れ基準", ["C03.success-criteria"]),
                        ("WBS", ["C06.task-decomposition"]),
                        ("ガントチャート", ["C06.scheduling"]),
                    ):
                        page.locator("#query").fill(query)
                        for expected in ids:
                            expect(cards.filter(has=page.locator("small", has_text=expected)).first).to_be_visible()
                    for query, name, role in (
                        ("OCR Tesseract", "Tesseract OCR", "実行"),
                        ("WBS NASA", "NASA Work Breakdown Structure Handbook", "手順"),
                        ("Gherkin 試験設計", "Gherkin シナリオ記述ガイド", "知識"),
                    ):
                        page.locator("#query").fill(query)
                        pair = cards.locator(".pair").filter(has=page.get_by_role("link", name=name))
                        expect(pair.locator("details")).not_to_have_attribute("open", "")
                        summary = pair.locator(":scope > p")
                        expect(summary).to_be_visible()
                        for label in (f"種類： {role}", "動作検証： 未検証", "E1 資料確認"):
                            expect(summary).to_contain_text(label)
                    page.locator("#advanced summary").click()
                    page.locator("#kind").select_option("executor")
                    expect(cards).to_have_count(0)
                    page.locator("#kind").select_option("knowledge")
                    expect(cards.first).to_be_visible()
                    page.locator("#support").select_option("E2")
                    expect(cards).to_have_count(0)
                    page.locator("#reset").click()
                    page.locator("#advanced summary").click()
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
                    fixture = context.new_page()
                    fixture.on("pageerror", lambda error: errors.append(str(error)))
                    check_relation_cases(fixture, path)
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
