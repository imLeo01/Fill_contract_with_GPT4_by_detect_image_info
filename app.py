import os, base64, json
from flask import Flask, render_template, request
from contract import ocr_image_openrouter, gen_vehicle_info
from contract_form import fill_contract_template  

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

TEMPLATE_DOCX = "hop-dong-mua-ban-xe-may__2405161917.docx"

@app.route("/", methods=["GET", "POST"])
def index():
    seller = buyer = xe = None
    seller_img = buyer_img = None
    contract_html = None

    if request.method == "POST":
        # Upload file
        seller_file = request.files.get("seller_file")
        buyer_file = request.files.get("buyer_file")

        if seller_file:
            seller_path = os.path.join(UPLOAD_FOLDER, "seller.jpg")
            seller_file.save(seller_path)
            seller = ocr_image_openrouter(seller_path)
            with open(seller_path, "rb") as f:
                seller_img = base64.b64encode(f.read()).decode("utf-8")

        if buyer_file:
            buyer_path = os.path.join(UPLOAD_FOLDER, "buyer.jpg")
            buyer_file.save(buyer_path)
            buyer = ocr_image_openrouter(buyer_path)
            with open(buyer_path, "rb") as f:
                buyer_img = base64.b64encode(f.read()).decode("utf-8")

        # Random thông tin xe
        xe = gen_vehicle_info()

        return render_template(
            "index.html",
            seller=seller, buyer=buyer, xe=xe,
            seller_img=seller_img, buyer_img=buyer_img,
            seller_json=json.dumps(seller, ensure_ascii=False),
            buyer_json=json.dumps(buyer, ensure_ascii=False),
            xe_json=json.dumps(xe, ensure_ascii=False)
        )

    return render_template("index.html")


@app.route("/render_contract", methods=["POST"])
def render_contract():
    seller = json.loads(request.form["seller"])
    buyer = json.loads(request.form["buyer"])
    xe = json.loads(request.form["xe"])

    mapping = {
    # ---- Bên bán (A) ----
        "seller_name": seller.get("full_name", ""),
        "seller_id": seller.get("id_number", ""),
        "seller_dob": seller.get("dob", ""),
        "seller_address": seller.get("address", ""),
        "seller_issued_date": seller.get("issued_date", ""),
        "seller_issued_place": seller.get("issued_place", ""),

        # ---- Bên mua (B) ----
        "buyer_name": buyer.get("full_name", ""),
        "buyer_id": buyer.get("id_number", ""),
        "buyer_dob": buyer.get("dob", ""),
        "buyer_address": buyer.get("address", ""),
        "buyer_issued_date": buyer.get("issued_date", ""),
        "buyer_issued_place": buyer.get("issued_place", ""),

        # ---- Xe ----
        "vehicle_plate": xe.get("bien_so", ""),
        "vehicle_brand": xe.get("nhan_hieu", ""),
        "vehicle_capacity": xe.get("dung_tich", ""),
        "vehicle_type": xe.get("loai", ""),
        "vehicle_color": xe.get("mau", ""),
        "vehicle_engine": xe.get("so_may", ""),
        "vehicle_frame": xe.get("so_khung", ""),
    }

    html_contract = fill_contract_template("hop-dong-mua-ban-xe-may__2405161917.docx",
                                       seller, buyer, xe)

    return render_template("index.html",
                           seller=seller,
                           buyer=buyer,
                           xe=xe,
                           contract_html=html_contract)


if __name__ == "__main__":
    app.run(debug=True)
