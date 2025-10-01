from docx import Document
import io

def fill_contract_template(template_path, seller, buyer, xe):
    # Đọc file docx mẫu
    doc = Document(template_path)

    # Tạo mapping từ placeholder sang dữ liệu thật
    mapping = {
        "{seller_name}": seller.get("full_name", ""),
        "{seller_dob}": seller.get("dob", ""),
        "{seller_id}": seller.get("id_number", ""),
        "{seller_issued_date}": seller.get("issued_date", ""),
        "{seller_issued_place}": seller.get("issued_place", ""),
        "{seller_address}": seller.get("address", ""),

        "{buyer_name}": buyer.get("full_name", ""),
        "{buyer_dob}": buyer.get("dob", ""),
        "{buyer_id}": buyer.get("id_number", ""),
        "{buyer_issued_date}": buyer.get("issued_date", ""),
        "{buyer_issued_place}": buyer.get("issued_place", ""),
        "{buyer_address}": buyer.get("address", ""),

        "{vehicle_plate}": xe.get("bien_so", ""),
        "{vehicle_brand}": xe.get("loai", ""),
        "{vehicle_capacity}": xe.get("dung_tich", ""),
        "{vehicle_type}": xe.get("dong_xe", ""),
        "{vehicle_color}": xe.get("mau", ""),
        "{vehicle_engine}": xe.get("so_may", ""),
        "{vehicle_frame}": xe.get("so_khung", "")
    }

    # Thay thế trong paragraphs
    for p in doc.paragraphs:
        for key, val in mapping.items():
            if key in p.text:
                inline = p.runs
                for i in range(len(inline)):
                    if key in inline[i].text:
                        inline[i].text = inline[i].text.replace(key, val)

    # Thay thế trong bảng (nếu có)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for key, val in mapping.items():
                        if key in p.text:
                            inline = p.runs
                            for i in range(len(inline)):
                                if key in inline[i].text:
                                    inline[i].text = inline[i].text.replace(key, val)

    # Xuất ra HTML string để hiển thị trên web
    html = ""
    for p in doc.paragraphs:
        html += f"<p>{p.text}</p>"
    return html
