from config.database import get_db


class HocPhiHocVien:

    @staticmethod
    def get(hv_id, lop_id):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM HOCPHI_HOCVIEN
            WHERE HV_ID = ? AND LOP_ID = ?
        """, (hv_id, lop_id))

        row = cur.fetchone()
        if not row:
            return None

        cols = [c[0] for c in cur.description]
        return dict(zip(cols, row))
    @staticmethod
    def get_ngay_bat_dau_ket_thuc(hv_id, lop_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                MIN(NgayBatDau) AS NgayBatDau,
                MAX(NgayKetThuc) AS NgayKetThuc
            FROM HOCPHI_HOCVIEN
            WHERE HV_ID = ? AND LOP_ID = ?
        """, (hv_id, lop_id))

        row = cur.fetchone()
        if row:
            return row["NgayBatDau"], row["NgayKetThuc"]
        return None, None

    @staticmethod
    def get_last_end_date(hv_id, lop_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT MAX(NgayKetThuc) AS LastEnd
            FROM HOCPHI_HOCVIEN
            WHERE HV_ID = ? AND LOP_ID = ?
        """, (hv_id, lop_id))
        row = cur.fetchone()
        return row["LastEnd"] if row else None

    @staticmethod
    def create(data):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO HOCPHI_HOCVIEN
            (HV_ID, LOP_ID, SoBuoiMotTuan, SoTuan,
             TongBuoi, BuoiDaHoc, BuoiConLai,
             NgayDong, NgayBatDau, NgayKetThuc, GhiChu)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["HV_ID"], data["LOP_ID"],
            data["SoBuoiMotTuan"], data["SoTuan"],
            data["TongBuoi"], data["BuoiDaHoc"], data["BuoiConLai"],
            data["NgayDong"], data["NgayBatDau"], data["NgayKetThuc"],
            data.get("GhiChu", "")
        ))
        conn.commit()
        return True

    @staticmethod
    def update_after_extend(hv_id, lop_id, tong_buoi, buoi_da_hoc, buoi_con_lai,
                            ngay_bat_dau, ngay_ket_thuc):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            UPDATE HOCPHI_HOCVIEN
            SET 
                TongBuoi = ?, 
                BuoiDaHoc = ?, 
                BuoiConLai = ?,
                NgayBatDau = ?, 
                NgayKetThuc = ?
            WHERE HV_ID = ? AND LOP_ID = ?
        """, (
            tong_buoi, buoi_da_hoc, buoi_con_lai,
            ngay_bat_dau, ngay_ket_thuc,
            hv_id, lop_id
        ))
        conn.commit()
        return True