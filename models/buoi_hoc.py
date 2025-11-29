from config.database import get_db

class BuoiHoc:

    @staticmethod
    def create(data):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            INSERT INTO BUOI_HOC (NgayHoc, LOP_ID)
            VALUES (?, ?)
        """

        cur.execute(sql, (
            data["NgayHoc"],
            data["LOP_ID"]
        ))
        conn.commit()
        return cur.lastrowid


    @staticmethod
    def get_hocvien_cua_buoi(buoi_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT hv.HV_ID, hv.HoTen
            FROM DIEM_DANH dd
            JOIN HOC_VIEN hv ON hv.HV_ID = dd.HV_ID
            WHERE dd.Buoi_ID = ?
        """

        cur.execute(sql, (buoi_id,))
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]
    
    @staticmethod
    def get(buoi_id):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("SELECT * FROM BUOI_HOC WHERE Buoi_ID = ?", (buoi_id,))
        row = cur.fetchone()

        if not row:
            return None

        columns = [col[0] for col in cur.description]
        return dict(zip(columns, row))
    
    @staticmethod
    def get_buoi_theo_ngay(ngay):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT * 
            FROM BUOI_HOC
            WHERE NgayHoc = ?
            ORDER BY LOP_ID
        """

        cur.execute(sql, (ngay,))
        rows = cur.fetchall()
        columns = [col[0] for col in cur.description]
        return [dict(zip(columns, r)) for r in rows]

    @staticmethod
    def get_by_lop_and_range(lop_id, from_date, to_date):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT 
                Buoi_ID,
                LOP_ID,
                NgayHoc,
                strftime('%d/%m/%Y', NgayHoc) AS NgayDDMMYYYY,
                CASE strftime('%w', NgayHoc)
                    WHEN '0' THEN 'CN'
                    WHEN '1' THEN 'T2'
                    WHEN '2' THEN 'T3'
                    WHEN '3' THEN 'T4'
                    WHEN '4' THEN 'T5'
                    WHEN '5' THEN 'T6'
                    WHEN '6' THEN 'T7'
                END AS Thu
            FROM BUOI_HOC
            WHERE LOP_ID = ?
            AND NgayHoc BETWEEN ? AND ?
            ORDER BY NgayHoc ASC
        """

        cur.execute(sql, (lop_id, from_date, to_date))
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

    @staticmethod
    def delete(buoi_id):
        conn = get_db()
        cur = conn.cursor()

        # Xóa trước điểm danh liên quan
        cur.execute("DELETE FROM DIEM_DANH WHERE Buoi_ID = ?", (buoi_id,))

        # Xóa buổi học
        cur.execute("DELETE FROM BUOI_HOC WHERE Buoi_ID = ?", (buoi_id,))

        conn.commit()
    @staticmethod
    def get_buoi_theo_lop_va_ngay(lop_id, ngay):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT * FROM BUOI_HOC
            WHERE LOP_ID = ? AND NgayHoc = ?
        """, (lop_id, ngay))
        row = cur.fetchone()
        return dict(zip([col[0] for col in cur.description], row)) if row else None
