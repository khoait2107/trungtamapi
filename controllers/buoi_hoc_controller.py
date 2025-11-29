from models.buoi_hoc import BuoiHoc
from models.lop_hoc import LopHoc
from models.hoc_vien import HocVien
from services.cache_service import invalidate

class BuoiHocController:

    @staticmethod
    def create(data):
        invalidate("buoi_hoc_all")
        return BuoiHoc.create(data)

    @staticmethod
    def get_hocvien_theo_lop(lop_id):
        return HocVien.get_by_lop(lop_id)
    @staticmethod
    def get_buoi(buoi_id):
        """Lấy thông tin 1 buổi học"""
        return BuoiHoc.get(buoi_id)
    @staticmethod
    def get_buoi_theo_ngay(ngay):
        return BuoiHoc.get_buoi_theo_ngay(ngay)
    
    @staticmethod
    def get_by_lop_and_range(lop_id, from_date, to_date):
        return BuoiHoc.get_by_lop_and_range(lop_id, from_date, to_date)
    @staticmethod
    def delete(buoi_id):
        return BuoiHoc.delete(buoi_id)
    @staticmethod
    def get_buoi_theo_lop_va_ngay(lop_id, ngay):
        return BuoiHoc.get_buoi_theo_lop_va_ngay(lop_id, ngay)