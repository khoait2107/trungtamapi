from models.hocphi_hocvien import HocPhiHocVien
from datetime import datetime, timedelta

class HocPhiHocVienController:

    @staticmethod
    def get(hv_id, lop_id):
        return HocPhiHocVien.get(hv_id, lop_id)

    @staticmethod
    def create(data):
        return HocPhiHocVien.create(data)

    @staticmethod
    def update(hv_id, lop_id, fields):
        return HocPhiHocVien.update(hv_id, lop_id, fields)
    
    @staticmethod
    def tinh_ngay_ket_thuc(ngay_bat_dau, thu_hoc, tong_buoi):
        start = datetime.strptime(ngay_bat_dau, "%Y-%m-%d")

        thu_py = [(t - 2) % 7 for t in thu_hoc]
        buoi_dem = 0
        ngay = start

        while True:
            if ngay.weekday() in thu_py:
                buoi_dem += 1
                if buoi_dem == tong_buoi:
                    return ngay.strftime("%Y-%m-%d")
            ngay += timedelta(days=1)