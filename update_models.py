#!/usr/bin/env python3
"""
سكربت التحديث اليومي التلقائي للمؤشر المفتوح لأفضل 50 نموذج ذكاء اصطناعي 2027.
يعمل عبر GitHub Actions يومياً لتحديث ملف models.json وتاريخ آخر تحقق.
"""
import json
import os
from datetime import datetime, timezone

DATA_FILE = "models.json"


def load_models():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_models(models):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(models, f, ensure_ascii=False, indent=2)


def update_daily():
    models = load_models()
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    if not models:
        print("ملف models.json غير موجود أو فارغ. يرجى تصديره من الصفحة أولاً.")
        return

    updated_count = 0
    for model in models:
        # تحديث تاريخ آخر تحقق تلقائياً لكل نموذج
        if model.get("updated") != today:
            model["updated"] = today
            updated_count += 1

    # ترتيب النماذج من الأعلى تقييماً إلى الأقل ثم حسب سخاء التوكنز المجانية
    models.sort(
        key=lambda m: (m.get("score", 0), m.get("tokenRank", 0)),
        reverse=True,
    )

    save_models(models)
    print(f"تم تحديث {updated_count} نموذجاً بتاريخ {today} وحفظ {DATA_FILE} بنجاح.")


if __name__ == "__main__":
    update_daily()
