from config.database import get_db

class RoleFeature:

    @staticmethod
    def get_features_of_role(role_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT Feature_ID 
            FROM ROLE_FEATURES 
            WHERE Role_ID = ?
        """, (role_id,))
        return [row["Feature_ID"] for row in cur.fetchall()]

    @staticmethod
    def delete_all(role_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("DELETE FROM ROLE_FEATURES WHERE Role_ID = ?", (role_id,))
        conn.commit()

    @staticmethod
    def add(role_id, feature_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO ROLE_FEATURES (Role_ID, Feature_ID)
            VALUES (?, ?)
        """, (role_id, feature_id))
        conn.commit()
