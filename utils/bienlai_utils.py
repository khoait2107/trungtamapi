# utils/bienlai_utils.py
import hashlib
from datetime import datetime
import qrcode
import base64
from io import BytesIO
from flask import url_for

SECRET_BIEN_LAI = "TRUNGTAM_SUPER_SECRET_2025"  # chỉ lưu trên server

def generate_bien_lai_code(bien_lai_id: int, ngay_dong: str) -> str:
    """
    bien_lai_id: ID tự tăng trong bảng LICHSU_HOCPHI
    ngay_dong: chuỗi 'YYYY-MM-DD HH:MM:SS' (hoặc YYYY-MM-DD)
    """
    raw = f"{bien_lai_id}{ngay_dong}{SECRET_BIEN_LAI}".encode("utf-8")
    hash8 = hashlib.sha256(raw).hexdigest()[:8].upper()
    return f"BL-{bien_lai_id}-{hash8}"

def parse_bien_lai_code(code: str):
    """
    BL-12345-ABCD1234 -> (12345, 'ABCD1234')
    """
    try:
        parts = code.split("-")
        if len(parts) != 3:
            return None, None
        return int(parts[1]), parts[2]
    except:
        return None, None


def make_qr_base64(app, ma_bien_lai: str) -> str:
    """
    Tạo QR base64 từ mã biên lai: nội dung là URL kiểm tra biên lai
    """
    with app.app_context():
        verify_url = url_for("hoc_phi_page.kiem_tra_bien_lai",
                             code=ma_bien_lai, _external=True)

    qr = qrcode.QRCode(box_size=4, border=1)
    qr.add_data(verify_url)
    qr.make(fit=True)

    img = qr.make_image()  # PIL Image
    buf = BytesIO()
    img.save(buf, format="PNG")
    base64_data = base64.b64encode(buf.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{base64_data}"
