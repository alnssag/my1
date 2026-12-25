import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODELS_PATH = ROOT / "models.json"

TIER_DEFAULTS = {
    "local": "Unlimited (Local)",
    "daily": "100K - 1M tokens/day",
    "monthly": "~30K/day (monthly pool)",
    "trial": "1K - 10K/day (trial)",
}

MODEL_QUOTAS = {
    "Gemini 2.5 Pro": "1M tokens/day (AI Studio free tier)",
    "Gemini 2.5 Flash": "1M tokens/day",
    "DeepSeek-R1": "Unlimited (Local)",
    "DeepSeek-V3": "Unlimited (Local)",
    "Groq Cloud Free": "14.4K req / ~500K tokens/day",
    "Cerebras Cloud Free": "Daily free tokens (high speed)",
}

def infer_quota(item: dict) -> str:
    name = str(item.get("name", "")).strip()
    if name in MODEL_QUOTAS:
        return MODEL_QUOTAS[name]
    if item.get("free_daily_tokens"):
        return str(item["free_daily_tokens"]).strip()
    tier = f"{item.get('limit_type', '')} {item.get('free_tier', '')}".lower()
    if any(k in tier for k in ("local", "محلي", "مفتوح المصدر")):
        return TIER_DEFAULTS["local"]
    if any(k in tier for k in ("month", "شهر")):
        return TIER_DEFAULTS["monthly"]
    if any(k in tier for k in ("trial", "تجريب", "1 توكن")):
        return TIER_DEFAULTS["trial"]
    return TIER_DEFAULTS["daily"]

def main() -> None:
    if not MODELS_PATH.exists():
        raise FileNotFoundError(f"Missing {MODELS_PATH}")

    raw = json.loads(MODELS_PATH.read_text(encoding="utf-8"))
    models = raw.get("models") if isinstance(raw, dict) else raw
    if not isinstance(models, list):
        raise ValueError("models.json must contain a list or {models: [...]}")

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for m in models:
        if isinstance(m, dict):
            m["free_daily_tokens"] = infer_quota(m)
            m["last_verified"] = today

    payload = raw if isinstance(raw, dict) else {"models": models}
    payload["updated_at_utc"] = datetime.now(timezone.utc).isoformat()
    payload["total_models"] = len(models)
    payload["daily_tokens_field"] = "free_daily_tokens"

    MODELS_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Synced {len(models)} models -> {today}")

if __name__ == "__main__":
    main()
