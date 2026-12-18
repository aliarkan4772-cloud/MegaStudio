from pathlib import Path
from playwright.sync_api import sync_playwright

def test_index_loads_autosaves_and_exports():
    html_file = Path("index.html")
    assert html_file.exists(), "index.html پیدا نشد"

    js_errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.on("pageerror", lambda err: js_errors.append(str(err)))
        page.goto(html_file.resolve().as_uri())

        assert page.title() != "", "عنوان صفحه خالی است"

        page.fill("#fIdea", "کافه کتاب تخصصی در تهران")
        page.click("#btnGen")

        # صبر برای پایان رندر غیرهمزمان و ظاهر شدن دکمه‌های جدید
        page.locator("#btnPptx").wait_for(state="visible", timeout=5000)
        page.locator("#btnPdf").wait_for(state="visible", timeout=5000)

        with page.expect_download() as dl_info:
            page.click("#btnPptx")
        download = dl_info.value
        assert download.suggested_filename.endswith(".pptx"), "نام فایل خروجی pptx نیست"

        # تست ذخیره خودکار پس از رفرش
        page.reload()
        assert page.locator("#fIdea").input_value() == "کافه کتاب تخصصی در تهران", "ذخیره خودکار کار نکرد"
        page.locator("#msHistoryBox").wait_for(state="visible", timeout=5000)
        assert len(js_errors) == 0, f"خطای جاوااسکریپت: {js_errors}"
        browser.close()

if __name__ == "__main__":
    test_index_loads_autosaves_and_exports()
    print("MegaStudio v13 UI, Auto-save & PPTX/PDF test passed.")
