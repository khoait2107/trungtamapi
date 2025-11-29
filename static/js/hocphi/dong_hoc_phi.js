let state = {
    hv: null,
    ds_lop: []
};

// ========================
// TÌM HỌC VIÊN
// ========================
async function searchHocVien() {
    const kw = document.getElementById("txtSearch").value.trim();
    if (!kw) return;

    const res = await fetch(`/api/hocphi/search?kw=${encodeURIComponent(kw)}`);
    const json = await res.json();

    if (json.status !== "success") {
        Swal.fire("Lỗi", json.message, "warning");
        return;
    }

    state.hv = json.data.hoc_vien;
    state.ds_lop = json.data.ds_lop;
    document.getElementById("hvId").value = state.hv.HV_ID;

    
    // Hiển thị box thông tin học viên
    document.getElementById("boxHv").classList.remove("d-none");

    document.getElementById("hvHoTen").innerText = state.hv.HoTen;
    document.getElementById("hvDienThoai").innerText = state.hv.DienThoai;
    document.getElementById("hvDiaChi").innerText = state.hv.DiaChi || "";

    // Gán Chế độ giảm
    document.getElementById("txtCheDo").value = state.hv.CheDoGiamGia || 1;

    // Load danh sách lớp
    const sel = document.getElementById("selLop");
    sel.innerHTML = "";

    state.ds_lop.forEach((lop, index) => {
    const opt = document.createElement("option");
    opt.value = lop.LOP_ID;
    opt.textContent = `${lop.TenLop} (${lop.TenCapDo})`;
    opt.dataset.capdoId = lop.CAPDO_ID;
    opt.dataset.caId = lop.CA_ID;

    if (index === 0) opt.selected = true;   // ⭐ CHỌN LỚP ĐẦU TIÊN

    sel.appendChild(opt);
});


    // Hiện box đóng học phí
    document.getElementById("boxDongHP").classList.remove("d-none");
     loadLichSuHocPhi(state.hv.HV_ID);
    // Auto chọn lớp đầu tiên
    chonLop();
    

}

async function loadLichSuHocPhi(hv_id) {
    const res = await fetch(`/api/hocphi/lich_su?hv_id=${hv_id}`);
    const json = await res.json();

    if (json.status !== "success") {
        document.getElementById("boxLichSu").classList.add("d-none");
        return;
    }

    const tbody = document.getElementById("tblLichSu");
    tbody.innerHTML = "";

    json.data.forEach(hp => {
        const tr = document.createElement("tr");

        tr.innerHTML = `
            <td>${hp.HP_ID}</td>
            <td>${hp.NgayDong}</td>
            <td>${hp.LOP_TEN}</td>
            <td>${hp.SoTuan}</td>
            <td>${hp.TongSoBuoi}</td>
            <td>${Number(hp.DonGiaBuoi).toLocaleString()} VND</td>
            <td>${Number(hp.TongTien).toLocaleString()} VND</td>
            <td>${hp.GhiChu || ""}</td>
        `;

        tbody.appendChild(tr);
    });

    document.getElementById("boxLichSu").classList.remove("d-none");
}

// ========================
// ON CHANGE LỚP
// ========================
async function chonLop() {
    const sel = document.getElementById("selLop");
    const opt = sel.options[sel.selectedIndex];
    if (!opt) return;

    // 👉 Gán đúng LOP_ID vào hidden input
    document.getElementById("lopId").value = opt.value;

    // Reset các ô tính toán
    document.getElementById("txtSoTuan").value = "";
    document.getElementById("txtTongSoBuoi").value = "";
    document.getElementById("txtDonGiaBuoi").value = "";
    document.getElementById("txtTongTien").value = "";

    // 👉 Gán Cấp độ (nếu format text là "Tên lớp (Cấp độ)")
    if (opt.textContent.includes("(")) {
        document.getElementById("txtCapDo").value =
            opt.textContent.split("(")[1].replace(")", "");
    }

    // 👉 Lấy số buổi / tuần
    const caId = Number(opt.dataset.caId);

    const res = await fetch(`/api/hocphi/so_buoi?ca_id=${caId}`);
    const json = await res.json();

    if (json.status === "success") {
        document.getElementById("txtSoBuoiTuan").value = json.data.so_buoi_tuan;
    } else {
        Swal.fire("Lỗi", json.message, "error");
    }
}



// ========================
// TÍNH HỌC PHÍ KHI NHẬP SỐ TUẦN
// ========================


async function tinhHocPhi() {
    const soBuoiTuan = Number(document.getElementById("txtSoBuoiTuan").value || 0);
    const soTuan = Number(document.getElementById("txtSoTuan").value || 0);
    const cheDoGiam = Number(document.getElementById("txtCheDo").value || 0);

    if (soBuoiTuan === 0 || soTuan === 0) return;

    const sel = document.getElementById("selLop");
    const opt = sel.options[sel.selectedIndex];

    const capdoId = Number(opt.dataset.capdoId);
    const caId = Number(opt.dataset.caId);

    const res = await fetch(`/api/hocphi/don_gia_buoi?capdo_id=${capdoId}&so_tuan=${soTuan}&ca_id=${caId}`);
    const json = await res.json();

    if (json.status !== "success") {
        Swal.fire("Lỗi", json.message, "warning");
        return;
    }

    const hp = json.data;

    // số thô từ API
    const donGiaBuoi = Number(hp.DonGiaBuoi);
    const tongBuoi = Number(hp.TongBuoi);

    // Hiển thị
    document.getElementById("txtTongSoBuoi").value = tongBuoi;
    document.getElementById("txtDonGiaBuoi").value = donGiaBuoi.toLocaleString("vi-VN");

    // Tính tổng tiền
    const tongTien = Math.round(donGiaBuoi * tongBuoi * (1 - cheDoGiam / 100));
    document.getElementById("txtTongTien").value = tongTien.toLocaleString("vi-VN");
}



document.getElementById("txtSoTuan").addEventListener("input", tinhHocPhi);

// ========================
// LƯU HỌC PHÍ
// ========================

async function dongHocPhi() {
    const currentHv = document.getElementById("hvId").value;
    const currentLop = document.getElementById("lopId").value;
       let data = {
        SoTuan: document.getElementById("txtSoTuan").value,
        SoBuoiMotTuan: document.getElementById("txtSoBuoiTuan").value,
        DonGiaBuoi: Number(document.getElementById("txtDonGiaBuoi").value.replace(/\./g, "")),
        TongTien: Number(document.getElementById("txtTongTien").value.replace(/\./g, "")),
        CapDoId: document.getElementById("selLop").selectedOptions[0].dataset.capdoId,
        GhiChu: document.getElementById("txtGhiChu").value,
        NgayDong: new Date().toISOString().slice(0, 10)
    };

   fetch(`/api/hocphi/them/${currentHv}/${currentLop}`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(data)
        })
        .then(async res => {
            const text = await res.text();
            console.log("RAW RESPONSE:", text);

            try {
                return JSON.parse(text);
            } catch (e) {
                console.error("JSON parse error:", e);
                throw e;
            }
        })
        .then(js => {
            Swal.fire("Thành công", js.message, "success").then(() => {
                window.location.href = `/hocphi/chitiet/${currentHv}/${currentLop}`;
            });
        })
        .catch(err => {
            Swal.fire("Lỗi", "Không xử lý được kết quả từ server", "error");
            console.error(err);
        });

}


let allHocVien = [];

// Hàm bỏ dấu tiếng Việt
function removeVietnamese(str) {
    return str.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
}

// Load toàn bộ học viên khi trang mở
async function loadAllHocVien() {
    const res = await fetch("/api/hocphi/all_hocvien");
    const json = await res.json();
    if (json.status === "success") {
        allHocVien = json.data.map(hv => ({
            ...hv,
            PhoneNoSpace: hv.DienThoai.replace(/\s+/g, "")   // <-- NEW
        }));
    }
}

// Gọi ngay khi trang load
document.addEventListener("DOMContentLoaded", loadAllHocVien);

const txtSearch = document.getElementById("txtSearch");
const suggest = document.getElementById("suggestList");

txtSearch.addEventListener("input", function () {
    const kw = this.value.trim();
    if (!kw) {
        suggest.style.display = "none";
        return;
    }

    const kwNoAccent = removeVietnamese(kw);

    const result = allHocVien.filter(hv =>
    removeVietnamese(hv.HoTen).includes(kwNoAccent) ||
    hv.DienThoai.replace(/\s+/g, "").includes(kw.replace(/\s+/g, "")) ||
    hv.PhoneNoSpace.includes(kw.replace(/\s+/g, ""))
);


    suggest.innerHTML = "";
    result.forEach(hv => {
        const li = document.createElement("li");
        li.className = "list-group-item list-group-item-action";
        li.textContent = `${hv.HoTen} (${hv.DienThoai})`;

        li.onclick = () => {
            txtSearch.value = hv.DienThoai;   // hoặc hv.HoTen
            suggest.style.display = "none";
            searchHocVien();  // tự động tìm học viên
        };

        suggest.appendChild(li);
    });

    suggest.style.display = result.length > 0 ? "block" : "none";
});

