from models.hoc_vien import HocVien
from models.dang_ky_lop import DangKyLop
from models.lich_su_hoc_phi import LichSuHocPhi
from models.ca_hoc_chuan import CaHocChuan
from models.banggia_hocphi import BangGiaHocPhi
from models.hoc_phi import HocPhi
from models.lop_hoc import LopHoc
from models.hocphi_hocvien import HocPhiHocVien
from services.cache_service import invalidate
from datetime import datetime, timedelta
from utils.hocphi_utils import tinh_ngay_ket_thuc
from utils.hocphi_utils import tao_lich_hoc

class HocPhiController:

    @staticmethod
    def search(kw):
        hv = HocVien.search_by_keyword(kw)
        if not hv:
            return None

        ds_lop = DangKyLop.get_lop_dang_hoc_by_hv(hv["HV_ID"])

        # Lấy chế độ giảm từ học viên
        chedo = float(hv.get("CheDoGiamGia", 1.0) or 1.0)

        return {
            "hoc_vien": hv,
            "ds_lop": ds_lop,
            "che_do": chedo
        }

    @staticmethod
    def get_don_gia_buoi(capdo_id, so_tuan, ca_id):
        # Lấy bảng giá theo CAPDO và số tuần
        bg = BangGiaHocPhi.get_gia(capdo_id, so_tuan)
        if not bg:
            return None, "Không tìm thấy bảng giá học phí"

        # Lấy số buổi / tuần từ CA_HOC_CHUAN
        ca = CaHocChuan.get_by_id(ca_id)
        if not ca:
            return None, "Không tìm thấy ca học"

        so_buoi_tuan = ca["SoBuoi"]

        tong_buoi = so_buoi_tuan * so_tuan

        don_gia_buoi = bg["DonGia"] / tong_buoi

        return {
            "SoTuan": so_tuan,
            "SoBuoiTuan": so_buoi_tuan,
            "TongBuoi": tong_buoi,
            "DonGiaGoi": bg["DonGia"],
            "DonGiaBuoi": round(don_gia_buoi)
        }, None

    
    @staticmethod
    def create(data):
        return HocPhi.create(data)
    
    @staticmethod
    def get_lich_su(hv_id):
        return LichSuHocPhi.get_by_hv_id(hv_id)

    @staticmethod
    def chi_tiet(hv_id, lop_id):
        hv = HocVien.get(hv_id)
        lop = LopHoc.get(lop_id)

        # Lấy lịch sử đóng học phí (các kỳ)
        lich_su = HocPhi.get_lich_su(hv_id, lop_id)

        # 1) Tổng buổi = tổng TongBuoi của tất cả kỳ đã đóng
        tong_buoi = 0
        if lich_su:
            for r in lich_su:
                # tùy cột của bạn là TongBuoi hay TongSoBuoi
                tong_buoi += int(r.get("TongBuoi") or r.get("TongSoBuoi") or 0)

        # 2) Đã học = số dòng điểm danh của HV trong lớp đó
        dd_rows = HocPhi.get_diem_danh(hv_id, lop_id)
        buoi_da_hoc = len(dd_rows) if dd_rows else 0

        # 3) Còn lại
        buoi_con_lai = max(tong_buoi - buoi_da_hoc, 0)

        # 4) Gói lại cho view dùng
        hp_view = {
            "TongBuoi":   tong_buoi,
            "BuoiDaHoc":  buoi_da_hoc,
            "BuoiConLai": buoi_con_lai,
            # tạm thời để trống, sau mình sẽ map từ bảng khác nếu cần
            "NgayBatDau": None,
            "NgayKetThuc": None,
        }

        return hv, lop, hp_view, lich_su


    @staticmethod
    def sap_het():
        return HocPhi.get_sap_het()

    @staticmethod
    def het():
        return HocPhi.get_het()

    @staticmethod
    def add(hv_id, lop_id, data):

        so_tuan      = int(data.get("SoTuan") or 0)
        so_buoi_tuan = int(data.get("SoBuoiMotTuan") or 0)
        tong_buoi    = so_tuan * so_buoi_tuan

        don_gia_buoi = float(data.get("DonGiaBuoi") or 0)
        tong_tien    = float(data.get("TongTien") or don_gia_buoi * tong_buoi)

        ngay_dong = data.get("NgayDong") or datetime.today().strftime("%Y-%m-%d")
        ghi_chu   = data.get("GhiChu", "")
        capdo_id  = data.get("CapDoId")

        # Lưu lịch sử
        LichSuHocPhi.add(
            hv_id, lop_id, capdo_id,
            ngay_dong,
            so_tuan, so_buoi_tuan, tong_buoi,
            don_gia_buoi, tong_tien,
            ghi_chu
        )

        # Lấy HOCPHI_HOCVIEN hiện tại
        hp = HocPhiHocVien.get(hv_id, lop_id)

        # Tính ngày bắt đầu = ngày đóng
        ngay_bat_dau = ngay_dong

        # Tính ngày kết thúc
        lop = LopHoc.get(lop_id)

        thu_list = list(map(int, lop["Thu"].split(",")))
        ngay_ket_thuc = tinh_ngay_ket_thuc(
            ngay_bat_dau=ngay_bat_dau,
            thu_hoc=thu_list,
            tong_buoi=tong_buoi
        )

        if hp is None:
            # Tạo mới FULL FIELD
            HocPhiHocVien.create({
                "HV_ID": hv_id,
                "LOP_ID": lop_id,
                "SoBuoiMotTuan": so_buoi_tuan,
                "SoTuan": so_tuan,
                "TongBuoi": tong_buoi,
                "BuoiDaHoc": 0,
                "BuoiConLai": tong_buoi,
                "NgayDong": ngay_dong,
                "NgayBatDau": ngay_bat_dau,
                "NgayKetThuc": ngay_ket_thuc,
                "GhiChu": ghi_chu
            })
        else:
            # Cập nhật gia hạn
            new_tong_buoi = hp["TongBuoi"] + tong_buoi
            buoi_da_hoc   = hp["BuoiDaHoc"]
            buoi_con_lai  = new_tong_buoi - buoi_da_hoc

            HocPhiHocVien.update_after_extend(
                hv_id, lop_id,
                new_tong_buoi, buoi_da_hoc, buoi_con_lai,
                ngay_bat_dau, ngay_ket_thuc
            )

        return {"status": "success", "message": "Gia hạn học phí thành công!"}

    @staticmethod
    def dong_hoc_phi(hv_id, lop_id, so_tuan, so_buoi_tuan, ngay_bat_dau, ghi_chu):

        # 1) Tính số buổi mới
        tong_buoi_moi = so_tuan * so_buoi_tuan

        # 2) Lấy record hiện tại
        hp = HocPhiHocVien.get(hv_id, lop_id)

        if hp:
            # Cập nhật học phí đang có
            buoi_con_lai = hp["BuoiConLai"] + tong_buoi_moi
            buoi_da_hoc = hp["BuoiDaHoc"]

            HocPhiHocVien.update_dates(
                hv_id, lop_id,
                NgayBatDau = ngay_bat_dau,
                NgayKetThuc = tinh_ngay_ket_thuc(
                    ngay_bat_dau,
                    thu_hoc = HocPhiController.get_thu_hoc(lop_id),
                    tong_buoi = buoi_con_lai
                ),
                BuoiConLai = buoi_con_lai
            )
        else:
            # Tạo mới
            HocPhiHocVien.add(
                hv_id, lop_id,
                TongBuoi = tong_buoi_moi,
                BuoiDaHoc = 0,
                BuoiConLai = tong_buoi_moi,
                NgayBatDau = ngay_bat_dau,
                NgayKetThuc = ...
            )

        # 3) Lưu vào lịch sử
        LichSuHocPhi.add(...)


    
    @staticmethod
    def tong_quan():
        """
        Lấy danh sách tổng quan học phí:
        - Học viên
        - Lớp
        - Giáo viên
        - Buổi còn lại
        """
        return HocPhi.tong_quan()

    @staticmethod
    def thong_ke():
        """
        Lấy thống kê:
        - con_buoi
        - sap_het
        - het
        """
        return HocPhi.thong_ke()
    
    @staticmethod
    def tinh_buoi_duoc_bu(hv_id, lop_id, so_buoi_mot_tuan):
        nghi_lien_tiep = HocPhi.dem_nghi_lien_tiep(hv_id, lop_id)
        nguong = so_buoi_mot_tuan * 2

        if nghi_lien_tiep >= nguong:
            return nghi_lien_tiep
        return 0
    
    @staticmethod
    def dem_nghi_lien_tiep(hv_id, lop_id):
        rows = HocPhi.get_diem_danh(hv_id, lop_id)

        dem = 0
        for r in rows:
            if r["TrangThai"] == "VANG":
                dem += 1
            else:
                break
        return dem

    @staticmethod
    def tinh_buoi_duoc_bu(hv_id, lop_id, so_buoi_mot_tuan):
        nghi = HocPhiController.dem_nghi_lien_tiep(hv_id, lop_id)
        nguong = so_buoi_mot_tuan * 2
        return nghi if nghi >= nguong else 0

    @staticmethod
    def dong_hoc_phi(data):

        hv_id  = data["hv_id"]
        lop_id = data["lop_id"]

        so_tuan  = int(data["SoTuan"])
        so_buoi  = int(data["SoBuoiMotTuan"])
        tong_buoi = so_buoi * so_tuan

        don_gia = float(data["DonGiaBuoi"])
        tong_tien = tong_buoi * don_gia
        ngay_dong = data["NgayDong"]
        ghi_chu = data.get("GhiChu","")

        # ✔ Lưu nhật ký
        LichSuHocPhi.add(
            hv_id, lop_id, data["CapDoId"], ngay_dong,
            so_tuan, so_buoi, tong_buoi,
            don_gia, tong_tien, ghi_chu
        )

        # ✔ Cập nhật học phí hiện tại
        hp = HocPhiHocVien.get(hv_id, lop_id)

        if hp is None:
            # tạo mới
            HocPhiHocVien.create(
                hv_id, lop_id,
                tong_buoi=tong_buoi,
                buoi_da_hoc=0
            )
        else:
            # update tổng buổi
            new_tong_buoi = hp["TongBuoi"] + tong_buoi
            HocPhiHocVien.update(
                hv_id, lop_id,
                tong_buoi=new_tong_buoi,
                buoi_da_hoc=hp["BuoiDaHoc"]
            )

    
    @staticmethod
    def them(hv_id, lop_id, data):
        so_tuan = int(data["SoTuan"])
        so_buoi_tuan = int(data["SoBuoiMotTuan"])
        ghi_chu = data.get("GhiChu", "")
        ngay_dong = data.get("NgayDong")

        tong_buoi = so_tuan * so_buoi_tuan

        # 1) Lưu vào LICHSU_HOCPHI
        LichSuHocPhi.add({
            "HV_ID": hv_id,
            "LOP_ID": lop_id,
            "SoTuan": so_tuan,
            "SoBuoiMotTuan": so_buoi_tuan,
            "TongBuoi": tong_buoi,
            "NgayDong": ngay_dong,
            "GhiChu": ghi_chu
        })

        # 2) Lấy học phí hiện tại để cập nhật tiếp
        hp = HocPhiHocVien.get(hv_id, lop_id)

        # Nếu chưa có, tạo mới
        if hp is None:
            HocPhiHocVien.create({
                "HV_ID": hv_id,
                "LOP_ID": lop_id,
                "TongBuoi": tong_buoi,
                "BuoiDaHoc": 0,
                "BuoiConLai": tong_buoi
            })
        else:
            # Nếu có, cộng dồn buổi
            new_con_lai = hp["BuoiConLai"] + tong_buoi

            HocPhiHocVien.update(hv_id, lop_id, {
                "BuoiConLai": new_con_lai,
                "TongBuoi": hp["TongBuoi"] + tong_buoi
            })

        return {"status":"success", "message":"Đóng học phí thành công"}

    @staticmethod
    def dong_hoc_phi(hv_id, lop_id, so_tuan, so_buoi_tuan, ngay_dong, ghi_chu=""):
        
        # tổng buổi mới
        tong_buoi_moi = so_tuan * so_buoi_tuan

        lop = LopHoc.get(lop_id)

        thu_list = list(map(int, lop["Thu"].split(",")))

        # Ngày bắt đầu = ngày đóng học phí
        ngay_bat_dau = ngay_dong

        # Tính ngày kết thúc
        ngay_ket_thuc = tinh_ngay_ket_thuc(
            ngay_bat_dau=ngay_bat_dau,
            thu_hoc=thu_list,
            tong_buoi=tong_buoi_moi
        )

        # Lưu vào lịch sử học phí
        LichSuHocPhi.add(
            hv_id, lop_id,
            lop["CAPDO_ID"],
            ngay_dong,
            so_tuan,
            so_buoi_tuan,
            tong_buoi_moi,
            lop["DonGiaBuoi"],
            lop["DonGiaBuoi"] * tong_buoi_moi,
            ghi_chu
        )

        # Kiểm tra học viên đã có record trong HOCPHI_HOCVIEN chưa
        hp_current = HocPhiHocVien.get(hv_id, lop_id)

        if not hp_current:
            HocPhiHocVien.create({
                "HV_ID": hv_id,
                "LOP_ID": lop_id,
                "SoBuoiMotTuan": so_buoi_tuan,
                "SoTuan": so_tuan,
                "TongBuoi": tong_buoi_moi,
                "BuoiDaHoc": 0,
                "BuoiConLai": tong_buoi_moi,
                "NgayDong": ngay_dong,
                "NgayBatDau": ngay_bat_dau,
                "NgayKetThuc": ngay_ket_thuc,
                "GhiChu": ghi_chu
            })
            return True

        # Nếu đã có → gia hạn
        tong_buoi_moi += hp_current["TongBuoi"]
        buoi_da_hoc = hp_current["BuoiDaHoc"]
        buoi_con_lai = tong_buoi_moi - buoi_da_hoc

        HocPhiHocVien.update_after_extend(
            hv_id, lop_id,
            tong_buoi_moi, buoi_da_hoc, buoi_con_lai,
            ngay_bat_dau, ngay_ket_thuc
        )

        return True

    
    @staticmethod
    def lich_hoc(hv_id, lop_id):
        # Lấy thông tin học viên
        from controllers.hoc_vien_controller import HocVienController
        hv = HocVienController.get_by_id(hv_id)

        # Lấy thông tin lớp
        lop = LopHoc.get_thong_tin_lich(lop_id)

        # Lấy thông tin học phí hiện tại
        hp = HocPhiHocVien.get(hv_id, lop_id)

        if not hp or not lop:
            return None, None, []

        ngay_bat_dau = hp["NgayBatDau"]
        tong_buoi = hp["TongBuoi"]
        buoi_da_hoc = hp["BuoiDaHoc"]

        # Xử lý danh sách thứ học (hỗ trợ 3,5 hoặc 3-5)
        thu_raw = str(lop["Thu"]).replace(" ", "")  # bỏ khoảng trắng

        if "," in thu_raw:
            thu_list = [int(x) for x in thu_raw.split(",")]
        elif "-" in thu_raw:
            thu_list = [int(x) for x in thu_raw.split("-")]
        else:
            thu_list = [int(thu_raw)]


        # Tính lịch
        lich = tao_lich_hoc(
            ngay_bat_dau=ngay_bat_dau,
            thu_hoc=thu_list,
            tong_buoi=tong_buoi,
            buoi_da_hoc=buoi_da_hoc
        )

        return hv, lop, lich