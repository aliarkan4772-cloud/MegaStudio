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
        assert page.locator("#output").inner_text().strip() != "", "خروجی تولید نشد"

        # تست دکمه دانلود پاورپوینت PPTX
        assert page.locator("#btnPptx").is_visible(), "دکمه PPTX نمایش داده نشد"
        assert page.locator("#btnPdf").is_visible(), "دکمه PDF نمایش داده نشد"
        with page.expect_download() as dl_info:
            page.click("#btnPptx")
        download = dl_info.value
        assert download.suggested_filename.endswith(".pptx"), "نام فایل خروجی pptx نیست"

        # تست ذخیره خودکار پس از رفرش
        page.reload()
        assert page.locator("#fIdea").input_value() == "کافه کتاب تخصصی در تهران", "ذخیره خودکار کار نکرد"
        assert page.locator("#msHistoryBox").is_visible(), "نوار تاریخچه نمایش داده نشد"
        assert len(js_errors) == 0, f"خطای جاوااسکریپت: {js_errors}"
        browser.close()

if __name__ == "__main__":
    test_index_loads_autosaves_and_exports()
    print("Web UI, Auto-save & PPTX/PDF test passed successfully.")
