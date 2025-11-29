from config.database import get_db
from datetime import date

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

        conn.commit()
        return cur.lastrowid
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

