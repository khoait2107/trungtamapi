from config.database import get_db

class Role:

    @staticmethod
    def get_all():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM ROLES ORDER BY TenChucDanh ASC")
        return cur.fetchall()

    @staticmethod
    def get(role_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM ROLES WHERE Role_ID = ?", (role_id,))
        return cur.fetchone()
