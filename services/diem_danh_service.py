# services/diem_danh_service.py
from models.diem_danh import DiemDanh


def thong_ke_diem_danh_hoc_vien(hv_id: int):
    """
    Ví dụ: thống kê số buổi đi học / nghỉ có phép / không phép của 1 học viên.
    """
    ds = DiemDanh.by_hoc_vien(hv_id)
    di_hoc = sum(1 for d in ds if d["TrangThai"] == "DI_HOC")
    nghi_cp = sum(1 for d in ds if d["TrangThai"] == "NGHI_CP")
    nghi_kp = sum(1 for d in ds if d["TrangThai"] == "NGHI_KP")
    return {
        "HV_ID": hv_id,
        "tong_buoi": len(ds),
        "di_hoc": di_hoc,
        "nghi_cp": nghi_cp,
        "nghi_kp": nghi_kp,
        "chi_tiet": ds,
    }
