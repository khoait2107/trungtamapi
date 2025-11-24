from config.database import get_db

class DiemDanh:

    @staticmethod
    def save(buoi_id, data_dict):
        conn = get_db()
        cur = conn.cursor()

        # Dữ liệu form: TrangThai_101, LyDo_101...
        for key, value in data_dict.items():
            if key.startswith("TrangThai_"):
                hv_id = key.replace("TrangThai_", "")
                trangthai = value
                lydo = data_dict.get("LyDo_" + hv_id, "")

                sql = """
                    INSERT OR REPLACE INTO DIEM_DANH (Buoi_ID, HV_ID, TrangThai, LyDo)
                    VALUES (?, ?, ?, ?)
                """
                cur.execute(sql, (buoi_id, hv_id, trangthai, lydo))

        conn.commit()
        return True
    
    @staticmethod
    def get_by_buoi(buoi_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT HV_ID, TrangThai
            FROM DIEM_DANH
            WHERE Buoi_ID = ?
        """
        cur.execute(sql, (buoi_id,))
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]
    
    @staticmethod
    def count_by_buoi(buoi_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT 
                SUM(CASE WHEN TrangThai = 'Có mặt' THEN 1 ELSE 0 END) AS SoCoMat,
                SUM(CASE WHEN TrangThai != 'Có mặt' THEN 1 ELSE 0 END) AS SoVang
            FROM DIEM_DANH
            WHERE Buoi_ID = ?
        """

        cur.execute(sql, (buoi_id,))
        row = cur.fetchone()

        return {
            "SoCoMat": row[0] or 0,
            "SoVang": row[1] or 0
        }

