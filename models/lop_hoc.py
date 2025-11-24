from config.database import get_db

class LopHoc:

    @staticmethod
    def get_all():
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT 
                lh.LOP_ID,
                lh.TenLop,
                cd.TenCapDo,
                cd.MaCD,
                ca.Thu,
                ca.GioBatDau,
                ca.GioKetThuc,
                gv.MaGV,
                lh.GhiChu
            FROM LOP_HOC lh
            LEFT JOIN CAP_DO cd ON lh.CAPDO_ID = cd.CAPDO_ID
            LEFT JOIN CA_HOC_CHUAN ca ON lh.CA_ID = ca.CA_ID
            LEFT JOIN GIAO_VIEN gv ON lh.GV_ID = gv.GV_ID
            ORDER BY lh.LOP_ID DESC
        """

        cur.execute(sql)
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]


    @staticmethod
    def get_hocvien(lop_id: int):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT 
                hv.HV_ID,
                hv.HoTen,
                hv.GioiTinh,
                hv.DienThoai,
                dk.NgayVaoHoc,
                dk.TrangThai
            FROM DANG_KY_LOP dk
            JOIN HOC_VIEN hv ON hv.HV_ID = dk.HV_ID
            WHERE dk.LOP_ID = ?
            ORDER BY hv.HoTen
        """

        rows = cur.execute(sql, (lop_id,)).fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]
    
    @staticmethod
    def get_hocvien_chua_co_lop(lop_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT HV_ID, HoTen, DienThoai
            FROM HOC_VIEN
            WHERE HV_ID NOT IN (
                SELECT HV_ID 
                FROM DANG_KY_LOP 
                WHERE LOP_ID = ?
            )
            ORDER BY HoTen
        """

        cur.execute(sql, (lop_id,))
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]

        return [dict(zip(cols, r)) for r in rows]


    @staticmethod
    def insert_hocvien(hv_id, lop_id):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO DANG_KY_LOP (HV_ID, LOP_ID, NgayVaoHoc, TrangThai)
            VALUES (?, ?, DATE('now'), 'Dang hoc')
        """, (hv_id, lop_id))

        conn.commit()

    def remove_hocvien(lop_id, hv_id):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM DANG_KY_LOP
            WHERE LOP_ID = ? AND HV_ID = ?
        """, (lop_id, hv_id))

        conn.commit()
        conn.close()

    @staticmethod
    def get(lop_id):
        conn = get_db()
        cur = conn.cursor()
        sql="""
        SELECT 
    lh.*, 
    ca.Thu, ca.GioBatDau, ca.GioKetThuc,
    gv.MaGV,
    cd.MaCD
FROM LOP_HOC lh
LEFT JOIN CA_HOC_CHUAN ca ON lh.CA_ID = ca.CA_ID
LEFT JOIN GIAO_VIEN gv ON lh.GV_ID = gv.GV_ID
LEFT JOIN CAP_DO cd ON lh.CAPDO_ID = cd.CAPDO_ID
WHERE lh.LOP_ID = ?
"""
        cur.execute(sql, (lop_id,))
        row = cur.fetchone()
        if not row:
            return None
        cols = [c[0] for c in cur.description]
        return dict(zip(cols, row))
    
    
    @staticmethod
    def xoa_lop(lop_id):
        conn = get_db()
        cur = conn.cursor()

        # Xóa học viên đăng ký lớp
        cur.execute("DELETE FROM DANG_KY_LOP WHERE LOP_ID = ?", (lop_id,))

        # Xóa các buổi học thuộc lớp (nếu có)
        cur.execute("DELETE FROM BUOI_HOC WHERE LOP_ID = ?", (lop_id,))

        # Xóa lớp
        cur.execute("DELETE FROM LOP_HOC WHERE LOP_ID = ?", (lop_id,))

        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def insert(data):
        conn = get_db()
        cur = conn.cursor()

        sql = """
        INSERT INTO LOP_HOC (TenLop, CAPDO_ID, COSO_ID, CA_ID, GV_ID, GhiChu)
        VALUES (?, ?, ?, ?, ?, ?)
        """

        cur.execute(sql, (
            data["TenLop"],
            data["CAPDO_ID"],
            data["COSO_ID"],
            data["CA_ID"],
            data["GV_ID"],
            data["GhiChu"]
        ))

        conn.commit()
        return cur.lastrowid

    @staticmethod
    def ds_capdo():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT CAPDO_ID,MaCD,TenCapDo FROM CAP_DO ORDER BY ThoiLuongThang")
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

    @staticmethod
    def ds_coso():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT COSO_ID, TenCoSo FROM CO_SO ORDER BY TenCoSo")
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

    @staticmethod
    def ds_ca():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT CA_ID, Thu, GioBatDau, GioKetThuc FROM CA_HOC_CHUAN")
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

    @staticmethod
    def ds_gv():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT GV_ID, MaGV, TenGV FROM GIAO_VIEN WHERE TrangThai='DANG_DAY'")
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

    @staticmethod
    def get_buoi_by_lop(lop_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT Buoi_ID, NgayHoc
            FROM BUOI_HOC
            WHERE LOP_ID = ?
            ORDER BY NgayHoc DESC
        """
        
        cur.execute(sql, (lop_id,))
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

