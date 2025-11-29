# models/hoc_phi.py
from config.database import get_db


class HocPhi:

    @staticmethod
    def bang_gia_by_capdo(capdo_id: int):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT * FROM HOC_PHI
            WHERE CAPDO_ID = ?
            ORDER BY SoTuan
        """, (capdo_id,))
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def find_gia(capdo_id: int, sotuan: int):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT * FROM HOC_PHI
            WHERE CAPDO_ID = ? AND SoTuan = ?
        """, (capdo_id, sotuan))
        row = cur.fetchone()
        conn.close()
        return dict(row) if row else None
    
    @staticmethod
    def create(data):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            INSERT INTO LICHSU_HOCPHI
            (HV_ID, LOP_ID, CAPDO_ID, NgayDong, SoTuan, SoBuoiTuan, TongSoBuoi,
            DonGiaBuoi, TongTien, GhiChu)
            VALUES (?, ?, ?, date('now'), ?, ?, ?, ?, ?, ?)
        """

        cur.execute(sql, (
            data["hv_id"], data["lop_id"], data["capdo_id"],
            data["so_tuan"], data["so_buoi_tuan"], data["tong_so_buoi"],
            data["don_gia_buoi"], data["tong_tien"], data["ghi_chu"]
        ))

        hp_id = cur.lastrowid
        conn.commit()
        conn.close()

        # CHỈ TRẢ VỀ ID
        return hp_id
    
    # Học phí hiện tại
    @staticmethod
    def get_current(hv_id, lop_id):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM HOCPHI_HOCVIEN
            WHERE HV_ID = ? AND LOP_ID = ?
            ORDER BY HP_ID DESC
            LIMIT 1
        """, (hv_id, lop_id))

        row = cur.fetchone()
        if not row:
            return None

        cols = [c[0] for c in cur.description]
        return dict(zip(cols, row))


    # Lịch sử học phí
    @staticmethod
    def get_lich_su(hv_id, lop_id):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM HOCPHI_HOCVIEN
            WHERE HV_ID = ? AND LOP_ID = ?
            ORDER BY HP_ID DESC
        """, (hv_id, lop_id))

        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]


    # Lấy danh sách học viên sắp hết buổi
    @staticmethod
    def get_sap_het():
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                hp.*,
                hv.HoTen,
                lh.TenLop
            FROM HOCPHI_HOCVIEN hp
            JOIN HOC_VIEN hv ON hv.HV_ID = hp.HV_ID
            JOIN LOP_HOC lh ON lh.LOP_ID = hp.LOP_ID
            WHERE hp.BuoiConLai > 0 AND hp.BuoiConLai <= 3
            ORDER BY hp.BuoiConLai ASC
        """)

        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]


    # Học viên đã hết học phí
    @staticmethod
    def get_het():
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                hp.*,
                hv.HoTen,
                lh.TenLop
            FROM HOCPHI_HOCVIEN hp
            JOIN HOC_VIEN hv ON hv.HV_ID = hp.HV_ID
            JOIN LOP_HOC lh ON lh.LOP_ID = hp.LOP_ID
            WHERE hp.BuoiConLai <= 0
        """)

        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]


    # Thêm kỳ học phí mới (gia hạn)
    @staticmethod
    def add(hv_id, lop_id, so_tuan, so_buoi_tuan, tong_buoi,
            buoi_da_hoc, buoi_con_lai, ngay_dong, ghichu):

        conn = get_db()
        cur = conn.cursor()

        # Tính ngày hết hạn
        cur.execute("SELECT date(?, '+' || ? || ' weeks')", (ngay_dong, so_tuan))
        ngay_het = cur.fetchone()[0]

        cur.execute("""
            INSERT INTO HOCPHI_HOCVIEN
            (HV_ID, LOP_ID, SoTuan, SoBuoiMotTuan,
            TongBuoi, BuoiDaHoc, BuoiConLai,
            NgayDong, NgayHetHan, GhiChu)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            hv_id, lop_id,
            so_tuan, so_buoi_tuan,
            tong_buoi, buoi_da_hoc, buoi_con_lai,
            ngay_dong, ngay_het, ghichu
        ))

        conn.commit()
        return True

    @staticmethod
    def tong_quan():
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT
                hv.HV_ID,
                hv.HoTen,
                lh.LOP_ID,
                lh.TenLop,
                gv.MaGV AS TenGV,
                hp.BuoiConLai
            FROM HOCPHI_HOCVIEN hp
            JOIN HOC_VIEN hv ON hp.HV_ID = hv.HV_ID
            JOIN LOP_HOC lh ON hp.LOP_ID = lh.LOP_ID
            LEFT JOIN GIAO_VIEN gv ON lh.GV_ID = gv.GV_ID
            ORDER BY hv.HoTen;

        """

        cur.execute(sql)
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]


    @staticmethod
    def thong_ke():
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT
                SUM(CASE WHEN BuoiConLai > 3 THEN 1 ELSE 0 END) AS con_buoi,
                SUM(CASE WHEN BuoiConLai BETWEEN 1 AND 3 THEN 1 ELSE 0 END) AS sap_het,
                SUM(CASE WHEN BuoiConLai = 0 THEN 1 ELSE 0 END) AS het
            FROM HOCPHI_HOCVIEN;

        """

        cur.execute(sql)
        return cur.fetchone()
    
    @staticmethod
    def get_buoi_hoc_cua_lop(lop_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT COUNT(*) AS so_buoi
            FROM BUOI_HOC
            WHERE LOP_ID = ?
        """, (lop_id,))
        return cur.fetchone()

    @staticmethod
    def get_diem_danh(hv_id, lop_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT dd.TrangThai
            FROM DIEM_DANH dd
            JOIN BUOI_HOC bh ON dd.BUOI_ID = bh.BUOI_ID
            WHERE dd.HV_ID = ?
              AND bh.LOP_ID = ?
            ORDER BY bh.NgayHoc DESC
        """, (hv_id, lop_id))
        return cur.fetchall()
