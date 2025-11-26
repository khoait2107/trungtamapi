# controllers/hoc_vien_controller.py
from models.hoc_vien import HocVien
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
