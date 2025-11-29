from config.database import get_db

class BangGiaHocPhi:

    @staticmethod
    def get_gia(capdo_id, so_tuan):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT *
            FROM BANGGIA_HOCPHI
            WHERE CAPDO_ID = ? AND SoTuan = ?
        """

        cur.execute(sql, (capdo_id, so_tuan))
        row = cur.fetchone()

        return dict(row) if row else None
    @staticmethod
    def get_all():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT bg.*, cd.MaCD
            FROM BANGGIA_HOCPHI bg
            LEFT JOIN CAP_DO cd ON bg.CAPDO_ID = cd.CAPDO_ID
            ORDER BY bg.HP_ID DESC
        """)
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]


    @staticmethod
    def add(data):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO BANGGIA_HOCPHI (CAPDO_ID, SoTuan, DonGia, GhiChu, NgayApDung)
            VALUES (?, ?, ?, ?, ?)
        """, (
            data["CAPDO_ID"],
            data["SoTuan"],
            data["DonGia"],
            data["GhiChu"],
            data["NgayApDung"]
        ))
        conn.commit()
        return True


    @staticmethod
    def update(hp_id, data):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            UPDATE BANGGIA_HOCPHI
            SET CAPDO_ID = ?, SoTuan = ?, DonGia = ?, GhiChu = ?, NgayApDung = ?
            WHERE HP_ID = ?
        """, (
            data["CAPDO_ID"],
            data["SoTuan"],
            data["DonGia"],
            data["GhiChu"],
            data["NgayApDung"],
            hp_id
        ))
        conn.commit()
        return True


    @staticmethod
    def delete(hp_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("DELETE FROM BANGGIA_HOCPHI WHERE HP_ID = ?", (hp_id,))
        conn.commit()
        return True