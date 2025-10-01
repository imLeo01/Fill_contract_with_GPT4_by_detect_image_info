import requests
import base64
import json
from config import OPENROUTER_API_KEY, MODEL

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def safe_json_parse(content: str):
    """Cố gắng parse JSON từ chuỗi text."""
    try:
        return json.loads(content)
    except Exception:
        try:
            start = content.find('{')
            end = content.rfind('}')
            if start != -1 and end > start:
                return json.loads(content[start:end+1])
        except Exception:
            pass
    return {"raw": content}


def ocr_image_openrouter(img_path):
    """
    OCR CCCD/Passport bằng OpenRouter GPT-4o-mini.
    Trả về dict JSON, nếu fail thì {'raw': <text>}.
    """
    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY chưa được set trong config.py!")

    # Encode ảnh base64
    with open(img_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode("utf-8")

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    user_text = (
        "Bạn là parser CCCD/Passport Việt Nam. "
        "Trích xuất JSON với các trường: "
        '{"so_cccd":"","ho_ten":"","ngay_sinh":"","gioi_tinh":"","quoc_tich":"","que_quan":"","thuong_tru":"","ngay_cap":""} '
        "Chỉ trả JSON đúng định dạng, không giải thích thêm."
    )

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "Bạn là OCR/Parser, chỉ trả JSON."},
            {"role": "user", "content": [
                {"type": "text", "text": user_text},
                {"type": "image_url", "image_url": f"data:image/jpeg;base64,{img_b64}"}
            ]}
        ]
    }

    r = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=120)
    r.raise_for_status()
    data = r.json()

    content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    return safe_json_parse(content)


def gen_vehicle_info():
    """
    Sinh ngẫu nhiên thông tin xe bằng GPT-4o mini (JSON).
    Nếu fail thì trả fallback.
    """
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    user_text = (
        "Sinh ngẫu nhiên thông tin xe máy dạng JSON với các trường: "
        '{"bien_so":"","loai":"","mau":"","so_may":"","so_khung":""}. '
        "Không giải thích thêm, chỉ JSON."
    )

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "Bạn là công cụ sinh dữ liệu JSON."},
            {"role": "user", "content": user_text}
        ]
    }

    try:
        r = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=60)
        r.raise_for_status()
        data = r.json()
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        return safe_json_parse(content)
    except Exception as e:
        print("⚠️ gen_vehicle_info error:", e)
        # fallback
        return {
            "bien_so": "59X1-123.45",
            "loai": "Honda Vision",
            "mau": "Đỏ",
            "so_may": "AB123456",
            "so_khung": "CD789101"
        }
