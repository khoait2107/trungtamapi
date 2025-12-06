from config.database import get_db
from datetime import date
from utils.bienlai_utils import generate_bien_lai_code

class LichSuHocPhi:

    @staticmethod
    def get_by_hoc_vien(hv_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
        SELECT h.*, l.TenLop
        FROM LICHSU_HOCPHI h
        JOIN LOP_HOC l ON h.LOP_ID = l.LOP_ID
        WHERE h.HV_ID = ?
        ORDER BY h.NgayDong DESC, h.HP_ID DESC
        """

        cur.execute(sql, (hv_id,))
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]

        return [dict(zip(cols, r)) for r in rows]


    @staticmethod
    def add(hv_id, lop_id, capdo_id, ngay_dong, so_tuan,
               so_buoi_tuan, tong_buoi, don_gia_buoi, tong_tien, ghi_chu):

        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO LICHSU_HOCPHI
            (HV_ID, LOP_ID, CAPDO_ID, NgayDong, 
             SoTuan, SoBuoiTuan, TongSoBuoi, 
             DonGiaBuoi, TongTien, GhiChu)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            hv_id, lop_id, capdo_id, ngay_dong,
            so_tuan, so_buoi_tuan, tong_buoi,
            don_gia_buoi, tong_tien, ghi_chu
        ))

        bien_lai_id = cur.lastrowid  # ID tự tăng

        # sinh mã biên lai chống giả
        ma_bien_lai = generate_bien_lai_code(bien_lai_id, ngay_dong)

        cur.execute("""
            UPDATE LICHSU_HOCPHI
            SET MaBienLai = ?
            WHERE rowid = ?
        """, (ma_bien_lai, bien_lai_id))

        conn.commit()
        return bien_lai_id, ma_bien_lai
    
    @staticmethod
    def get_by_id(hp_id):
        conn = get_db()
        cur = conn.cursor()
        
        sql = "SELECT * FROM LICHSU_HOCPHI WHERE HP_ID = ?"
        
        cur.execute(sql, (hp_id,))
        row = cur.fetchone()  # lấy 1 dòng duy nhất

        if not row:
            return None

        cols = [c[0] for c in cur.description]
        
        return dict(zip(cols, row))  # trả về 1 dict duy nhất

    @staticmethod
    def get_by_hv_id(hv_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT 
                hp.HP_ID,
                hp.HV_ID,
                hp.LOP_ID,
                hp.CAPDO_ID,
                hp.NgayDong,
                hp.SoTuan,
                hp.TongSoBuoi,
                hp.DonGiaBuoi,
                hp.TongTien,
                hp.GhiChu,
                l.TenLop AS LOP_TEN
            FROM LICHSU_HOCPHI hp
            LEFT JOIN LOP_HOC l ON hp.LOP_ID = l.LOP_ID
            WHERE hp.HV_ID = ?
            ORDER BY hp.HP_ID DESC
        """

        cur.execute(sql, (hv_id,))
        rows = cur.fetchall()

        if not rows:
            return []

        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

    @staticmethod
    def get_all_bien_lai():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT L.*, HV.HoTen, LOP.TenLop
            FROM LICHSU_HOCPHI L
            LEFT JOIN HOC_VIEN HV ON HV.HV_ID = L.HV_ID
            LEFT JOIN LOP_HOC LOP ON LOP.LOP_ID = L.LOP_ID
            ORDER BY L.NgayDong DESC
        """)
        rows = cur.fetchall()

        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]
    
    @staticmethod
    def get_by_id(lsh_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT L.*, HV.HoTen, HV.DienThoai,
                LOP.TenLop, ch.Thu, ch.GioBatDau, ch.GioKetThuc
            FROM LICHSU_HOCPHI L
            LEFT JOIN HOC_VIEN HV ON HV.HV_ID = L.HV_ID
            LEFT JOIN LOP_HOC LOP ON LOP.LOP_ID = L.LOP_ID
            LEFT JOIN CA_HOC_CHUAN ch ON ch.CA_ID = LOP.CA_ID        
            WHERE L.HP_ID = ?
        """, (lsh_id,))
        
        row = cur.fetchone()
        if not row:
            return None

        cols = [c[0] for c in cur.description]
        return dict(zip(cols, row))
    @staticmethod
    def cancel(bien_lai_id, ly_do):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            UPDATE LICHSU_HOCPHI
            SET TrangThai = 'Huy',
                LyDoHuy = ?,
                NgayHuy = DATETIME('now', 'localtime')
            WHERE HP_ID = ?
        """, (ly_do, bien_lai_id))
        conn.commit()

    @staticmethod
    def update_status(lsh_id, status):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            UPDATE LICHSU_HOCPHI
            SET TrangThai = ?
            WHERE HP_ID = ?
        """, (status, lsh_id))
        conn.commit()
