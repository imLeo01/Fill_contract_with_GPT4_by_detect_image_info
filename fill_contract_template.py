from docx import Document

def fill_contract_template(template_path, seller, buyer, xe):
    # mapping chỉ 1 người bán
    mapping = {
        "seller_name": seller.get("full_name", ""),
        "seller_id": seller.get("id_number", ""),
        "seller_dob": seller.get("dob", ""),
        "seller_address": seller.get("address", ""),
        "seller_issued_date": seller.get("issued_date", ""),
        "seller_issued_place": seller.get("issued_place", ""),

        "buyer_name": buyer.get("full_name", ""),
        "buyer_id": buyer.get("id_number", ""),
        "buyer_dob": buyer.get("dob", ""),
        "buyer_address": buyer.get("address", ""),
        "buyer_issued_date": buyer.get("issued_date", ""),
        "buyer_issued_place": buyer.get("issued_place", ""),

        "vehicle_plate": xe.get("bien_so", ""),
        "vehicle_brand": xe.get("nhan_hieu", ""),
        "vehicle_capacity": xe.get("dung_tich", ""),
        "vehicle_type": xe.get("loai", ""),
        "vehicle_color": xe.get("mau", ""),
        "vehicle_engine": xe.get("so_may", ""),
        "vehicle_frame": xe.get("so_khung", ""),
    }

    doc = Document(template_path)

    def replace_in_paragraph(paragraph):
        # gộp tất cả run
        full_text = "".join(run.text for run in paragraph.runs)
        for key, val in mapping.items():
            full_text = full_text.replace(f"{{{key}}}", str(val))
        # xóa cũ + ghi lại
        if paragraph.runs:
            paragraph.runs[0].text = full_text
            for i in range(1, len(paragraph.runs)):
                paragraph.runs[i].text = ""

    def replace_in_table(table):
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    replace_in_paragraph(p)

    # duyệt toàn bộ văn bản
    for p in doc.paragraphs:
        replace_in_paragraph(p)
    for t in doc.tables:
        replace_in_table(t)

    # trả về HTML để render web
    html_content = ""
    for p in doc.paragraphs:
        html_content += f"<p>{p.text}</p>"
    return html_content
