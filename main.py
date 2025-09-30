import requests
import base64
import json
from docx import Document

# --- CONFIG ---
OPENROUTER_API_KEY = "OpenRouter API Key của bạn"
MODEL = "openai/gpt-4o-mini"   # có hỗ trợ Vision
# ---------------

# --- OCR CCCD ---
def encode_image(image_path):
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def parse_cccd_image(image_path):
    """Dùng GPT-4o-mini Vision để đọc CCCD"""
    img_b64 = encode_image(image_path)

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "HTTP-Referer": "http://localhost",
        "X-Title": "CCCD Parser"
    }

    prompt = """
    Bạn là parser CCCD/CMND Việt Nam.
    Hãy trích xuất thông tin thành JSON với các keys:
    full_name, dob (YYYY-MM-DD), gender, id_number,
    issued_date (YYYY-MM-DD), issued_place,
    address, expiry_date (YYYY-MM-DD).
    Nếu không có thì để rỗng.
    """

    data = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": f"data:image/jpeg;base64,{img_b64}"
                    }
                ]
            }
        ]
    }

    resp = requests.post("https://openrouter.ai/api/v1/chat/completions",
                         headers=headers, json=data)
    resp.raise_for_status()
    result = resp.json()["choices"][0]["message"]["content"]

    try:
        parsed = json.loads(result)
    except:
        m = result.find("{")
        n = result.rfind("}")
        parsed = json.loads(result[m:n+1]) if m >= 0 and n >= 0 else {}

    return parsed

# --- Đọc & ghi hợp đồng ---
def read_docx(path):
    doc = Document(path)
    text = []
    for p in doc.paragraphs:
        text.append(p.text)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    text.append(p.text)
    return "\n".join(text)

def write_docx(text, path):
    doc = Document()
    for line in text.split("\n"):
        doc.add_paragraph(line)
    doc.save(path)

# --- Điền hợp đồng ---
def generate_filled_contract(contract_text, seller, buyer):
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "HTTP-Referer": "http://localhost",
        "X-Title": "Contract Filler"
    }

    prompt = f"""
Bạn là trợ lý pháp lý.
Nhiệm vụ: điền hợp đồng mua bán xe máy.

- Tôi cung cấp hợp đồng mẫu có các chỗ trống (……).
- Tôi cung cấp thông tin CCCD của bên bán và bên mua.
- Bạn hãy tạo thông tin xe hợp lý (biển số, nhãn hiệu, loại, số máy, số khung, màu sắc, số đăng ký).
- Điền tất cả chỗ trống trong hợp đồng, giữ nguyên văn phong pháp lý, không được bỏ sót.
- Điền tên vào chỗ chữ ký của bên bán và bên mua.
---

### Văn bản hợp đồng mẫu:
{contract_text}

---

### Thông tin bên bán (A):
{json.dumps(seller, ensure_ascii=False, indent=2)}

### Thông tin bên mua (B):
{json.dumps(buyer, ensure_ascii=False, indent=2)}

---

Kết quả: Trả lại toàn bộ hợp đồng đã điền sẵn.
"""

    data = {"model": MODEL, "messages": [{"role": "user", "content": prompt}]}
    resp = requests.post("https://openrouter.ai/api/v1/chat/completions",
                         headers=headers, json=data)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]

# --- MAIN ---
if __name__ == "__main__":
    # file ảnh CCCD
    seller_cccd_img = "seller_cccd.jpg"
    buyer_cccd_img = "buyer_cccd.jpg"

    # file hợp đồng gốc
    template_docx = "hop-dong-mua-ban-xe-may__2405161917.docx"
    out_docx = "contract_filled.docx"

    # OCR CCCD
    print("🔎 Đang đọc CCCD bên bán...")
    seller = parse_cccd_image(seller_cccd_img)
    print("✅ Seller:", seller)

    print("🔎 Đang đọc CCCD bên mua...")
    buyer = parse_cccd_image(buyer_cccd_img)
    print("✅ Buyer:", buyer)

    # đọc hợp đồng
    contract_text = read_docx(template_docx)

    # gửi GPT để điền + tự bịa thông tin xe
    print("✍️ Đang điền thông tin vào hợp đồng...")
    filled_text = generate_filled_contract(contract_text, seller, buyer)

    # lưu file mới
    write_docx(filled_text, out_docx)
    print("📄 Hợp đồng đã tạo:", out_docx)
