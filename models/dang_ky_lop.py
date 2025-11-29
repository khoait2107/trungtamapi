from config.database import get_db

class DangKyLop:

    @staticmethod
    def get_lop_dang_hoc_by_hv(hv_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
        SELECT 
            l.LOP_ID,
            l.TenLop,
            l.CAPDO_ID,
            l.CA_ID,
            cd.TenCapDo,
            ca.SoBuoi,
            ca.TenCa
        FROM DANG_KY_LOP d
        JOIN LOP_HOC l ON d.LOP_ID = l.LOP_ID
        LEFT JOIN CAP_DO cd ON l.CAPDO_ID = cd.CAPDO_ID
        LEFT JOIN CA_HOC_CHUAN ca ON l.CA_ID = ca.CA_ID
        WHERE d.HV_ID = ?
    """

        cur.execute(sql, (hv_id,))
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]

        return [dict(zip(cols, r)) for r in rows]
    
    @staticmethod
    def get_lop_by_lopid(lop_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT l.*, l.CA_ID, l.CAPDO_ID, c.TenCapDo
            FROM LOP_HOC l
            LEFT JOIN CAP_DO c ON l.CAPDO_ID = c.CAPDO_ID
            WHERE l.LOP_ID = ?
        """

        cur.execute(sql, (lop_id,))
        row = cur.fetchone()

        return dict(row) if row else None
