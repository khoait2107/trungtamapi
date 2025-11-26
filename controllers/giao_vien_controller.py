from models.giao_vien import GiaoVien
from services.cache_service import invalidate
import datetime

class GiaoVienController:

    @staticmethod
    def get_all():
        return GiaoVien.get_all()

    @staticmethod
    def get_by_id(gv_id):
        return GiaoVien.get_by_id(gv_id)

    @staticmethod
    def delete(gv_id):
        invalidate("giaovien_all")
        invalidate(f"giaovien_{gv_id}")
        return GiaoVien.delete(gv_id)
    @staticmethod
    def update(gv_id, data):
        from services.cache_service import invalidate

        invalidate(f"giaovien_{gv_id}")
        invalidate("giaovien_all")

        return GiaoVien.update(gv_id, data)
    @staticmethod
    def get_statistic(gv_id):
        today = datetime.date.today()

        so_lop = GiaoVien.count_lop(gv_id)
        so_buoi_thang = GiaoVien.count_buoi_thang(gv_id, today.month, today.year)
        danh_sach_lop = GiaoVien.get_lop_dang_day(gv_id)
        lich_tuan = GiaoVien.get_lich_tuan(gv_id)

        return {
            "so_lop": so_lop,
            "so_buoi_thang": so_buoi_thang,
            "danh_sach_lop": danh_sach_lop,
            "lich_tuan": lich_tuan
        }