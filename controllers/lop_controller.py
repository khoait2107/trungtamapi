from models.lop_hoc import LopHoc
from services.cache_service import get_or_set

class LopController:

    @staticmethod
    def list_lop():
        ds= LopHoc.get_all()
        for lop in ds:
            lop["SiSo"] = LopHoc.get_siso(lop["LOP_ID"])
        return ds

    @staticmethod
    def get_lop(lop_id):
        lop = LopHoc.get(lop_id)
        lich_su = LopHoc.lich_su_gv(lop_id)
        return lop, lich_su
    
    @staticmethod
    def get_lop_info(lop_id):
        """Trả về thông tin lớp dạng DICT (đúng cấu trúc)"""
        return LopHoc.get(lop_id)


    @staticmethod
    def hocvien_trong_lop(lop_id):
        return LopHoc.get_hocvien(lop_id)
    @staticmethod
    def hocvien_chua_co_lop(lop_id):
        return LopHoc.get_hocvien_chua_co_lop(lop_id)


    @staticmethod
    def them_hoc_vien_vao_lop(hv_id, lop_id):
        return LopHoc.insert_hocvien(hv_id, lop_id)
    
    @staticmethod
    def xoa_hoc_vien(lop_id, hv_id):
        return LopHoc.remove_hocvien(lop_id, hv_id)
    
    @staticmethod
    def xoa_lop(lop_id):
        return LopHoc.xoa_lop(lop_id)
    
    @staticmethod
    def tao_lop(form):
        return LopHoc.insert(form)


    @staticmethod
    def ds_capdo():
        return LopHoc.ds_capdo()

    @staticmethod
    def ds_coso():
        return LopHoc.ds_coso()

    @staticmethod
    def ds_ca():
        return LopHoc.ds_ca()

    @staticmethod
    def ds_gv():
        return LopHoc.ds_gv()

    @staticmethod
    def buoi_cua_lop(lop_id):
        """Lấy danh sách buổi học của 1 lớp"""
        return LopHoc.get_buoi_by_lop(lop_id)
    @staticmethod
    def thay_gv(lop_id, gv_id):
        LopHoc.thay_giao_vien(lop_id, gv_id)
        return {"status": "success", "message": "Đã thay giáo viên thành công"}
    @staticmethod
    def lop_dang_day():
        return LopHoc.get_lop_dang_day()
    
    @staticmethod
    def lop_chua_co_gv():
        return LopHoc.lop_chua_co_gv()
    @staticmethod
    def dem_gv():
        return LopHoc.dem_giao_vien()

    @staticmethod
    def dem_hocvien():
        return LopHoc.dem_hoc_vien()
    @staticmethod
    def danh_sach_siso_lop():
        ds = LopHoc.get_all()

        for lop in ds:
            lop["SiSo"] = LopHoc.get_siso(lop["LOP_ID"])

        return ds


    @staticmethod
    def danh_sach_gv():
        return LopHoc.ds_gv()
    @staticmethod
    def ds_hocvien_trong_lop(lop_id):
        return LopHoc.get_hocvien(lop_id)
    
    @staticmethod
    def them_nhieu_hocvien(lop_id, hv_ids):
        added_ids = []
        for hv_id in hv_ids:
            if LopHoc.hocvien_ton_tai_trong_lop(lop_id, hv_id):
                continue  # bỏ qua nếu đã có
            LopHoc.insert_hocvien(hv_id,lop_id)
            added_ids.append(hv_id)
        return added_ids






