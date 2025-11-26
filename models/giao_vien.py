from config.database import get_db

class GiaoVien:

    @staticmethod
    def get_all():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT GV_ID, MaGV,TenGV, DienThoai, DiaChi, GioiTinh, ChuyenMon, GhiChu, TinhTrang
            FROM GIAO_VIEN
            ORDER BY TenGV
        """)
        rows = cur.fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def get_by_id(gv_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM GIAO_VIEN WHERE GV_ID = ?", (gv_id,))
        row = cur.fetchone()
        return dict(row) if row else None  # chỉ 1 dòng duy nhất

    @staticmethod
    def delete(gv_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("DELETE FROM GIAO_VIEN WHERE GV_ID = ?", (gv_id,))
        conn.commit()
        return True
    @staticmethod
    def update(gv_id, data):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            UPDATE GIAO_VIEN SET
                TenGV = ?,
                GioiTinh = ?,
                DienThoai = ?,
                DiaChi = ?,
                ChuyenMon = ?,
                GhiChu = ?,
                TinhTrang = ?
            WHERE GV_ID = ?
        """

        params = (
            data.get("TenGV"),
            data.get("GioiTinh"),
            data.get("DienThoai"),
            data.get("DiaChi"),
            data.get("ChuyenMon"),
            data.get("GhiChu"),
            data.get("TinhTrang"),
            gv_id
        )

        cur.execute(sql, params)
        conn.commit()
        return True
    @staticmethod
    def count_lop(gv_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT COUNT(*) AS total
            FROM LOP_HOC
            WHERE GV_ID = ?
        """, (gv_id,))
        row = cur.fetchone()
        return row["total"]

    @staticmethod
    def count_buoi_thang(gv_id, month, year):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT SUM(dkl.SoBuoi) AS total
            FROM DANG_KY_LOP dkl
            JOIN LOP_HOC l ON dkl.LOP_ID = l.LOP_ID
            WHERE l.GV_ID = ?
            AND substr(dkl.NgayKhaiGiang,1,7) <= ?
            AND substr(dkl.NgayKetThuc,1,7) >= ?

        """, (gv_id, f"{month:02d}", f"{month:02d}", str(year), str(year)))
        row = cur.fetchone()
        return row["total"] if row["total"] else 0

    @staticmethod
    def get_lop_dang_day(gv_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
            l.LOP_ID,
            l.TenLop,
            l.GioBatDau,
            l.GioKetThuc,
            l.CapDo,
            (
                SELECT COUNT(*) 
                FROM DANG_KY_LOP dkl 
                WHERE dkl.LOP_ID = l.LOP_ID
            ) AS SoHocVien
        FROM LOP_HOC l
        WHERE l.GV_ID = ?
        ORDER BY l.LOP_ID;

        """, (gv_id,))
        return [dict(r) for r in cur.fetchall()]
    @staticmethod
    def get_lich_tuan(gv_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT Thu, GioBatDau, GioKetThuc, LOP_ID
            FROM LOP_HOC
            WHERE GV_ID = ?
            ORDER BY Thu;

        """, (gv_id,))
        return [dict(r) for r in cur.fetchall()]





