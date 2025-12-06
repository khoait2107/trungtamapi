from datetime import datetime
from openpyxl.utils.datetime import from_excel

def parse_excel_date(value):
    """
    Nhận vào:
        - datetime (Excel date)
        - số seri (44561)
        - chuỗi dd/mm/yyyy
    Trả về dạng yyyy-mm-dd
    """
    if value is None or value == "":
        return ""

    # Nếu là số -> Excel Serial Date
    if isinstance(value, (int, float)):
        try:
            dt = from_excel(value)
            return dt.strftime("%Y-%m-%d")
        except:
            return ""

    # Nếu là datetime -> format lại
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")

    # Nếu là string dd/mm/yyyy → yyyy-mm-dd
    s = str(value).strip()
    if "/" in s:
        try:
            d, m, y = s.split("/")
            return f"{y}-{m}-{d}"
        except:
            return s

    return s

def normalize_date(value):
            """Nhận datetime hoặc string và trả về yyyy-mm-dd hoặc ''."""
            if value is None or value == "":
                return ""
            if isinstance(value, datetime):
                return value.strftime("%Y-%m-%d")
            # string
            s = str(value).strip()
            # dạng dd/mm/yyyy
            if "/" in s:
                try:
                    dd, mm, yy = s.split("/")
                    return f"{yy}-{mm}-{dd}"
                except:
                    return s
            return s  # đã là yyyy-mm-dd hoặc dạng khác
def safe_str(value):
    if value is None:
        return ""
    return str(value).strip()
