# MegaStudio — دستورهای متداول
# اجرا:  make <target>

.PHONY: help install test lint package web ui clean all

PY ?= python3
OUT ?= ./out

help:            ## نمایش این راهنما
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	  awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

install:         ## نصب وابستگی‌ها
	$(PY) -m pip install -r requirements.txt

test:            ## اجرای تست‌های خودکار
	$(PY) -m pytest tests/ -v || $(PY) tests/test_megastudio.py

lint:            ## بررسی سینتکس همهٔ فایل‌های پایتون
	@find . -name '*.py' -not -path './out/*' | while read f; do \
	  $(PY) -m py_compile "$$f" && echo "OK $$f"; \
	done

package:         ## ساخت پکیج کامل نمونه (خط فرمان)
	$(PY) scripts/generate_full_package.py \
	  --idea "یه برند پوشاک می‌خوام" \
	  --industry "پوشاک" \
	  --audience "جوان‌های ۱۸-۳۰ ساله" \
	  --lang fa --platform instagram --out $(OUT)

web:             ## ساخت نسخهٔ وب تک‌فایل (webpages/megastudio/index.html)
	$(PY) scripts/build_web.py

ui:              ## اجرای رابط کاربری Streamlit
	streamlit run app/streamlit_app.py

clean:           ## پاک کردن خروجی‌های موقت
	rm -rf $(OUT) __pycache__ */__pycache__ */*/__pycache__ .pytest_cache

all: lint test web    ## بررسی، تست و ساخت نسخهٔ وب
