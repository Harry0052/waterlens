"""The README, validation note, and static page must keep the measured headline."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_readme_states_the_false_positive_burden():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "Python" in text
    assert "40,428" in text
    assert "28,043" in text
    assert "9,663" in text
    assert "https://harry0052.github.io/waterlens/" in text
    assert "https://waterlens-benchmark.harrymalhi.chatgpt.site/" in text
    assert "```mermaid" in text
    assert "docs/images/benchmark-desktop.png" in text
    assert (ROOT / "docs/images/benchmark-desktop.png").is_file()


def test_validation_matches_the_real_benchmark():
    text = (ROOT / "docs/validation.md").read_text(encoding="utf-8")
    assert "no external household dataset" not in text.lower()
    assert "synthetic only" not in text.lower()
    measured, fixture = text.split("## Generated-fixture event scorer", 1)
    assert "40,428" in measured
    assert "28,043" in measured
    assert "9,663" in measured
    assert "generated" in fixture.lower()


def test_data_sources_record_licence_and_rows():
    text = (ROOT / "docs/data-sources.md").read_text(encoding="utf-8")
    assert "CC BY-SA 4.0" in text
    assert "40,428" in text
    assert "30,744" in text
    assert "ed8e0e25a174459cf1b573c679af25ddd490573c49d8dcff5215fc6e343efdfd" in text


def test_demo_uses_relative_urls_and_states_the_finding():
    html = (ROOT / "demo/index.html").read_text(encoding="utf-8")
    script = (ROOT / "demo/app.js").read_text(encoding="utf-8")
    assert "28,043" in html
    assert "9,663" in html
    assert "40,428" in html
    assert 'href="style.css"' in html
    assert 'src="app.js"' in html
    assert 'href="/' not in html
    assert 'src="/' not in html
    assert "benchmark.json" in script
    workflow = (ROOT / ".github/workflows/pages.yml").read_text(encoding="utf-8")
    assert "actions/configure-pages@" in workflow
    assert "actions/upload-pages-artifact@" in workflow
    assert "actions/deploy-pages@" in workflow
