from models.giao_vien import GiaoVien
from models.lop_hoc import LopHoc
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
    def create(form):
        invalidate("giaovien_all")
        return GiaoVien.create(form)
    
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
    @staticmethod
    def get_lich_tuan(gv_id):
        return GiaoVien.get_lich_tuan(gv_id)
    
    @staticmethod
    def giao_vien_chua_phan_cong():
        return GiaoVien.giao_vien_chua_phan_cong()

    @staticmethod
    def lop_chua_co_gv():
        return LopHoc.lop_chua_co_gv()

    @staticmethod
    def giao_vien_kha_dung_theo_ca(ca_id):
        return GiaoVien.giao_vien_kha_dung_theo_ca(ca_id)
    @staticmethod
    def phan_cong(gv_id, lop_id):
        # Nếu giáo viên đã dạy lớp khác trong cùng CA_ID => báo lỗi
        if LopHoc.giao_vien_bi_trung_ca(gv_id, lop_id):
            return {
                "status": "error",
                "message": "Giáo viên đã có lớp trong cùng ca học, không thể phân công thêm."
            }

        LopHoc.phan_cong_giao_vien(gv_id, lop_id)
        return {"status": "success", "message": "Phân công thành công"}


