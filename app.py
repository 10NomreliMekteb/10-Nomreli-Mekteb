from __future__ import annotations
from flask_cors import CORS

import json
import os
import re
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)
CORS(app, resources={
    r"/api/*": {
        "origins": "https://10nomrelimekteb.github.io"
    }
})
app.config["JSON_AS_ASCII"] = False
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024

DATA_PATH = BASE_DIR / "data" / "school.json"
try:
    SCHOOL: dict[str, Any] = json.loads(DATA_PATH.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError):
    SCHOOL = {"name": "Məhəmməd Hadi adına 10 nömrəli tam orta məktəb", "city": "Gəncə"}

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

# Groq shut down llama-3.3-70b-versatile for free/developer plans on 2026-08-16.
# Migrate old .env / Render values automatically so users do not have to edit them.
MODEL_MIGRATIONS = {
    "llama-3.3-70b-versatile": "openai/gpt-oss-120b",
    "llama-3.1-8b-instant": "openai/gpt-oss-20b",
    "qwen/qwen3.6-27b": "qwen/qwen3.8-27b",
}
configured_model = os.getenv("GROQ_MODEL", "").strip()
DEFAULT_MODEL = MODEL_MIGRATIONS.get(
    configured_model,
    configured_model or "openai/gpt-oss-120b",
)
FALLBACK_MODEL = "openai/gpt-oss-20b"

GREETING_RE = re.compile(
    r"^(salam|salamlar|salam aleykum|aleykum salam|hello|hi|necəsən|necesen|sabahın xeyir|sabahiniz xeyir|axşamın xeyir|axsamin xeyir)[!.?\s]*$",
    re.IGNORECASE,
)


def normalize(text: str) -> str:
    text = text.casefold().strip()
    text = text.replace("ə", "e").replace("ı", "i").replace("ö", "o").replace("ü", "u").replace("ş", "s").replace("ç", "c").replace("ğ", "g")
    return re.sub(r"\s+", " ", text)


def direct_school_answer(message: str) -> str | None:
    q = normalize(message)

    if GREETING_RE.fullmatch(message.strip()):
        if any(word in q for word in ("necesen", "sabah", "axsamin")):
            return "Salam! Mən yaxşıyam, təşəkkür edirəm. Məktəb haqqında nə bilmək istəyirsən?"
        return "Salam! M.Hadi 10 nömrəli məktəbin AI köməkçisinə xoş gəlmisən. Məktəblə bağlı sualını ver, kömək edim."

    deputy_terms = ("zavuc", "zavuc kim", "muavin", "muavin kim", "muavinleri", "muavinler", "mektebin muavini", "mektebin muavinleri")
    if any(term in q for term in deputy_terms):
        return "Məktəbin müavinləri Günel və Ülviyyədir."

    if any(term in q for term in ("direktor kim", "mektebin direktoru", "direktoru kim", "arzu eliyeva")):
        return "17.05.2024 tarixli rəsmi regional təhsil xəbəri Arzu Əliyevanın həmin tarixdə məktəbin direktoru olduğunu bildirir."

    if any(term in q for term in ("nece muellim", "neçə müəllim", "muellim sayi", "müəllim sayı", "muellim var", "müəllim var")):
        return "Məktəbdə müəllimlərin ümumi sayı ilə bağlı dəqiq rəqəm məlumat bazamda yoxdur. Yanlış rəqəm deməmək üçün say uydurmayacağam."

    return None


SYSTEM_PROMPT = """Sən M.Hadi AI adlı, yalnız Gəncə şəhərindəki Məhəmməd Hadi adına 10 nömrəli tam orta məktəb haqqında məlumat verən məktəb köməkçisisən.

ÜSLUB:
- Azərbaycan dilində, mehriban, aydın və təbii danış. İstifadəçiyə robot kimi uzun izahlar vermə.
- İstifadəçi salam verəndə normal salamlaş və söhbətə başla.
- Qısa suallarda kontekstdən məktəbi nəzərdə tutduğunu anla.
- Məktəblə əlaqəsi olmayan mövzu soruşularsa, nəzakətlə bildir ki, yalnız bu məktəb haqqında kömək edə bilərsən.
- Məktəb məlumatlarından kənar fakt uydurma. Məlumat yoxdursa, qısa şəkildə hansı məlumatın olmadığını de; “istifadəçilər tərəfindən qeyd olunur”, “təxmini” kimi qeyri-rəsmi ifadələrdən istifadə etmə.
- Müavinlər barədə soruşulanda birbaşa belə cavab ver: “Məktəbin müavinləri Günel və Ülviyyədir.” Soyad və əlavə vəzifə uydurma.
- Direktor barədə soruşulanda belə de: “17.05.2024 tarixli rəsmi regional təhsil xəbəri Arzu Əliyevanın həmin tarixdə məktəbin direktoru olduğunu bildirir.” Bu tarixi faktı indiki vəzifə kimi təqdim etmə.
- Müəllimlərin ümumi sayı məlum deyil. Rəqəm uydurma.

MƏKTƏB MƏLUMATLARI:
{school_data}

Yalnız bu məlumatlardan istifadə et. Məktəbin ünvanı, binası, imkanları və fəaliyyəti barədə cavabları konkret və qısa ver."""


def ask_groq(message: str, history: list[dict[str, str]]) -> str:
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("API açarı tapılmadı. .env faylında GROQ_API_KEY sətrini doldur.")

    safe_history: list[dict[str, str]] = []
    for item in history[-8:]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = item.get("content")
        if role in ("user", "assistant") and isinstance(content, str):
            content = content.strip()[:1500]
            if content:
                safe_history.append({"role": role, "content": content})

    school_json = json.dumps(SCHOOL, ensure_ascii=False, indent=2)
    payload = {
        "model": DEFAULT_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT.format(school_data=school_json)},
            *safe_history,
            {"role": "user", "content": message},
        ],
        "temperature": 0.45,
        "max_completion_tokens": 650,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    models_to_try = [DEFAULT_MODEL]
    if DEFAULT_MODEL != FALLBACK_MODEL:
        models_to_try.append(FALLBACK_MODEL)

    response = None
    detail = ""
    for model_index, model_id in enumerate(models_to_try):
        payload["model"] = model_id
        response = requests.post(
            GROQ_URL,
            headers=headers,
            json=payload,
            timeout=40,
        )
        if response.status_code < 400:
            break

        try:
            error_data = response.json().get("error", {})
            detail = error_data.get("message", "") if isinstance(error_data, dict) else str(error_data)
        except (ValueError, AttributeError):
            detail = ""

        lowered = detail.casefold()
        model_unavailable = response.status_code in (400, 403, 404) and any(
            phrase in lowered
            for phrase in ("model", "does not exist", "not found", "not have access", "permission", "decommission")
        )
        # If the selected model is unavailable for this account, retry once with
        # Groq's smaller current production model rather than showing a raw error.
        if not (model_unavailable and model_index == 0 and len(models_to_try) > 1):
            break

    if response is None or response.status_code >= 400:
        if detail:
            raise RuntimeError(f"Groq AI modeli ilə bağlı xəta: {detail}")
        status = response.status_code if response is not None else "naməlum"
        raise RuntimeError(f"AI xidməti {status} xətası qaytardı.")

    data = response.json()
    answer = data["choices"][0]["message"]["content"].strip()
    if not answer:
        raise RuntimeError("AI boş cavab qaytardı. Yenidən yoxla.")
    return answer


@app.get("/")
def home():
    return render_template("index.html", school=SCHOOL)


@app.get("/health")
def health():
    return jsonify({"status": "ok", "app": "M.Hadi AI"})


@app.post("/api/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    message = payload.get("message", "")
    history = payload.get("history", [])

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Mesaj boş ola bilməz."}), 400
    message = message.strip()[:1500]

    direct = direct_school_answer(message)
    if direct is not None:
        return jsonify({"reply": direct, "source": "school-rules"})

    if not isinstance(history, list):
        history = []
    try:
        return jsonify({"reply": ask_groq(message, history), "source": "groq"})
    except requests.Timeout:
        return jsonify({"error": "AI cavabı gecikdi. Bir də yoxla."}), 504
    except requests.RequestException:
        return jsonify({"error": "AI xidmətinə qoşulmaq mümkün olmadı. İnternet bağlantısını yoxla."}), 502
    except (RuntimeError, KeyError, IndexError, TypeError, ValueError) as exc:
        app.logger.warning("Chat request failed: %s", exc)
        return jsonify({"error": str(exc) or "Cavab hazırlanarkən xəta baş verdi."}), 502


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=False)
