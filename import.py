import sqlite3
import random

DB_PATH = r"D:/trungtamapi/db/QLTT.db"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# 1. Lấy danh sách HV chưa có lớp
cur.execute("""
    SELECT HV_ID FROM HOC_VIEN
    WHERE HV_ID NOT IN (SELECT HV_ID FROM DANG_KY_LOP)
""")
hv_list = [row[0] for row in cur.fetchall()]

print("Số lượng HV chưa có lớp:", len(hv_list))


# 2. Lấy danh sách tất cả LOP_ID hiện có
cur.execute("SELECT LOP_ID FROM LOP_HOC")
lop_list = [row[0] for row in cur.fetchall()]

if not lop_list:
    print("❌ Không có lớp nào trong LOP_HOC.")
    exit()

print("Số lượng lớp hiện có:", len(lop_list))


# 3. Gán ngẫu nhiên
count = 0
for hv in hv_list:
    lop = random.choice(lop_list)
    cur.execute("""
        INSERT INTO DANG_KY_LOP (HV_ID, LOP_ID, TrangThai)
        VALUES (?, ?, 'DangHoc')
    """, (hv, lop))
    count += 1
    print(f"Đã xếp HV {hv} vào lớp {lop}")

conn.commit()
conn.close()

print("\n🎉 Hoàn tất!", count, "học viên đã được xếp lớp ngẫu nhiên.")
