from pathlib import Path
from playwright.sync_api import sync_playwright

def test_index_loads_cleanly():
    candidates = [Path("index.html"), Path("dist/index.html")] + list(Path(".").rglob("index.html"))
    html_file = next((p for p in candidates if p.exists()), None)
    assert html_file is not None, "index.html پیدا نشد"

    js_errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.on("pageerror", lambda err: js_errors.append(str(err)))
        page.goto(html_file.resolve().as_uri())
        assert page.title() != "", "عنوان صفحه خالی است"
        assert len(js_errors) == 0, f"خطای جاوااسکریپت: {js_errors}"
        browser.close()

if __name__ == "__main__":
    test_index_loads_cleanly()
    print("Web UI test passed successfully.")
