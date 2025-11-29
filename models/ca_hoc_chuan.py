from config.database import get_db

class CaHocChuan:

    @staticmethod
    def get_by_id(ca_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT *
            FROM CA_HOC_CHUAN
            WHERE CA_ID = ?
        """

        cur.execute(sql, (ca_id,))
        row = cur.fetchone()

        return dict(row) if row else None
