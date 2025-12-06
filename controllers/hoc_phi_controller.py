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
        ngaybatdau, ngayketthuc = HocPhiHocVien.get_ngay_bat_dau_ket_thuc(hv_id, lop_id)

        # 1) Tổng buổi = tổng TongBuoi của tất cả kỳ đã đóng
        tong_buoi = 0
        if lich_su:
            for r in lich_su:
                tong_buoi += int(r.get("TongBuoi") or r.get("TongSoBuoi") or 0)

        # 2) Đã học = số dòng điểm danh
        dd_rows = HocPhi.get_diem_danh(hv_id, lop_id)
        buoi_da_hoc = len(dd_rows) if dd_rows else 0

        # ⭐ 3) BUỔI CÒN LẠI (BẠN ĐÃ BỎ QUÊN)
        buoi_con_lai = max(tong_buoi - buoi_da_hoc, 0)

        # ⭐ 4) Số ngày còn lại của kỳ học phí
        days_left = None
        if ngayketthuc:
            try:
                dt_end = datetime.strptime(ngayketthuc, "%Y-%m-%d")
                today = datetime.today()
                days_left = (dt_end.date() - today).days
            except:
                days_left = None

        # 5) Trả về view
        hp_view = {
            "TongBuoi": tong_buoi,
            "BuoiDaHoc": buoi_da_hoc,
            "BuoiConLai": buoi_con_lai,
            "NgayBatDau": ngaybatdau,
            "NgayKetThuc": ngayketthuc,
            "NgayConLai": days_left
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
        from datetime import datetime, timedelta, date

        # ========= 1) LẤY INPUT =========
        so_tuan      = int(data.get("SoTuan") or 0)
        so_buoi_tuan = int(data.get("SoBuoiMotTuan") or 0)
        tong_buoi    = so_tuan * so_buoi_tuan

        don_gia_buoi = float(data.get("DonGiaBuoi") or 0)
        tong_tien    = float(data.get("TongTien") or (don_gia_buoi * tong_buoi))

        ngay_dong = data.get("NgayDong") or date.today().strftime("%Y-%m-%d")
        ghi_chu   = data.get("GhiChu", "")
        capdo_id  = data.get("CapDoId")
        thu_hoc   = data.get("ThuHoc", [])  # [2,4,6] hoặc []

        # ========= 2) LƯU LỊCH SỬ HỌC PHÍ =========
        LichSuHocPhi.add(
            hv_id, lop_id, capdo_id,
            ngay_dong,
            so_tuan, so_buoi_tuan, tong_buoi,
            don_gia_buoi, tong_tien,
            ghi_chu
        )

        return {
            "status": "success",
            "message": "Đóng học phí thành công!",
        }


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
        bien_lai_id, ma_bien_lai = LichSuHocPhi.add(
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
        return {
            "BienLaiId": bien_lai_id,
            "MaBienLai": ma_bien_lai
        }
       
    @staticmethod
    def get_bien_lai(bl_id):
        return LichSuHocPhi.get_by_id(bl_id)

    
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
    
    @staticmethod
    def list_bien_lai():
        return LichSuHocPhi.get_all_bien_lai()
    @staticmethod
    def get_bien_lai(lsh_id):
        return LichSuHocPhi.get_by_id(lsh_id)
    @staticmethod
    def huy_bien_lai(bien_lai_id, ly_do):
        return LichSuHocPhi.cancel(bien_lai_id, ly_do)
    
    @staticmethod
    def get_thong_tin_tinh_hoc_phi(lsh_id):
        bien_lai = LichSuHocPhi.get_by_id(lsh_id)
        if not bien_lai:
            return {"error": "Biên lai không tồn tại"}

        hv = HocVien.get(bien_lai["HV_ID"])
        lop = LopHoc.get(bien_lai["LOP_ID"])
        hp_hv = HocPhiHocVien.get(bien_lai["HV_ID"], bien_lai["LOP_ID"])

        so_buoi_da_hoc = hp_hv["BuoiDaHoc"] if hp_hv else 0
        tong_buoi_con_lai = hp_hv.get("BuoiConLai", 0) if hp_hv else 0

        # 1) Ngày bắt đầu mới = Ngày kết thúc kỳ trước (nếu có) hoặc hôm nay
        last_end = HocPhiHocVien.get_last_end_date(bien_lai["HV_ID"], bien_lai["LOP_ID"])
        if last_end:
            ngay_bat_dau = last_end
        else:
            ngay_bat_dau = datetime.today().strftime("%Y-%m-%d")

        # 2) Tính ngày kết thúc (tạm ước tính: mỗi buổi ~ 1.3 ngày)
        so_buoi = bien_lai["TongSoBuoi"]          # <-- dùng đúng tên cột
        ngay_ket_thuc_dt = datetime.strptime(ngay_bat_dau, "%Y-%m-%d") + timedelta(days=so_buoi * 1.3)
        ngay_ket_thuc = ngay_ket_thuc_dt.strftime("%Y-%m-%d")

        return {
            "HoTen": hv["HoTen"],
            "TenLop": lop["TenLop"],
            "SoTuan": bien_lai["SoTuan"],
            "SoBuoiMotTuan": bien_lai["SoBuoiTuan"],
            "TongBuoi": bien_lai["TongSoBuoi"],

            "SoBuoiCo": tong_buoi_con_lai,
            "SoBuoiNo": max(0, so_buoi_da_hoc - bien_lai["TongSoBuoi"]),

            "NgayBatDau": ngay_bat_dau,
            "NgayKetThuc": ngay_ket_thuc,
        }
    @staticmethod
    def use_bien_lai(lsh_id):
            bl = LichSuHocPhi.get_by_id(lsh_id)
            if not bl:
                return {"status": "error", "message": "Biên lai không tồn tại"}

            # Cập nhật trạng thái
            LichSuHocPhi.update_status(lsh_id, "DaSuDung")

            return {"status": "success", "message": "Đã sử dụng biên lai thành công!"}
