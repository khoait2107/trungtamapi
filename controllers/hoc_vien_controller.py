# controllers/hoc_vien_controller.py
from models.hoc_vien import HocVien
from utils.hocvien_utils import parse_excel_date, normalize_date, safe_str
from openpyxl import load_workbook
import io
from datetime import datetime
from services.cache_service import get_or_set, invalidate



class HocVienController:

    @staticmethod
    def list_hoc_vien():
        return get_or_set("hocvien_all", HocVien.get_all)


    @staticmethod
    def get_hoc_vien(hv_id: int):
        key = f"hocvien_{hv_id}"
        return get_or_set(key, lambda: HocVien.get(hv_id))
    
    @staticmethod
    def get_all():
     return get_or_set("hocvien_all", HocVien.get_all)
    
    @staticmethod
    def get_all_with_lop():
        return HocVien.get_all_with_lop()
    
    @staticmethod
    def get_by_id(hv_id: int):
        key = f"hocvien_{hv_id}"
        return get_or_set(key, lambda: HocVien.get(hv_id))

    @staticmethod
    def get_lop_by_hocvien(hv_id):
        return HocVien.get_lop_by_hocvien(hv_id)

    @staticmethod
    def get_hocphi(hv_id):
        return HocVien.get_hocphi(hv_id)

    @staticmethod
    def ds_lop_chuaxep():
        return HocVien.ds_lop_chuaxep()
    
    @staticmethod
    def xep_lop(hv_id, lop_id):
        return HocVien.xep_lop(hv_id, lop_id)
    
    @staticmethod
    def add_hocvien(data):
        invalidate("hocvien_all")   # xóa cache cũ
        return HocVien.add_hocvien(data)
    
    @staticmethod
    def update(hv_id, data):
        from services.cache_service import invalidate

        invalidate(f"hocvien_{hv_id}")
        invalidate("hocvien_all")

        return HocVien.update(hv_id, data)
    
    
    @staticmethod
    def import_from_excel(file_storage):
        """
        Đọc file Excel, map vào cấu trúc HOC_VIEN và gọi Model.add_hocvien
        """
        

        # Xóa cache danh sách cũ
        invalidate("hocvien_all")

        # Đọc file Excel
        file_bytes = file_storage.read()
        wb = load_workbook(filename=io.BytesIO(file_bytes), data_only=True)
        ws = wb.active

        # Dòng header
        header_row = next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
        headers = [str(h).strip() if h is not None else "" for h in header_row]

        # Kỳ vọng các cột khớp với tên:
        # HoTen, GioiTinh, NgaySinh, DiaChi, DienThoai, Truong, LopChinhQuy, NgayBatDau, CheDoGiamGia, TrangThai
        required_cols = ["HoTen", "GioiTinh", "NgaySinh", "DiaChi",
                         "DienThoai", "Truong", "LopChinhQuy",
                         "NgayBatDau", "CheDoGiamGia", "TrangThai"]

        # Kiểm tra thiếu cột
        missing = [c for c in required_cols if c not in headers]
        if missing:
            return {
                "status": "error",
                "message": f"Thiếu các cột bắt buộc: {', '.join(missing)}",
                "errors": []
            }

        created = 0
        errors = []

        row_index = 1
        for row in ws.iter_rows(min_row=2, values_only=True):
            row_index += 1
            if all(v is None or str(v).strip() == "" for v in row):
                continue  # bỏ qua dòng trống

            row_dict = dict(zip(headers, row))

            try:
                data = {
                    "HoTen": safe_str(row_dict.get("HoTen")),
                    "GioiTinh": safe_str(row_dict.get("GioiTinh")),
                    "NgaySinh": parse_excel_date(row_dict.get("NgaySinh")),
                    "DiaChi": safe_str(row_dict.get("DiaChi")),
                    "DienThoai": safe_str(row_dict.get("DienThoai")),
                    "Truong": safe_str(row_dict.get("Truong")),
                    "LopChinhQuy": safe_str(row_dict.get("LopChinhQuy")),
                    "NgayBatDau": parse_excel_date(row_dict.get("NgayBatDau")),
                    "CheDoGiamGia": row_dict.get("CheDoGiamGia") or 0,
                    "TrangThai": safe_str(row_dict.get("TrangThai") or "DangHoc")
}


                if not data["HoTen"]:
                    errors.append(f"Dòng {row_index}: Thiếu HoTen")
                    continue

                HocVien.add_hocvien(data)
                created += 1

            except Exception as e:
                errors.append(f"Dòng {row_index}: {e}")

        if errors and created > 0:
            return {"status": "partial", "created": created, "errors": errors}
        elif errors and created == 0:
            return {"status": "error", "created": 0, "errors": errors}
        else:
            return {"status": "success", "created": created, "errors": []}
        
