let importedData = [];

function previewData() {
    let fileInput = document.getElementById("fileExcel");
    if (!fileInput.files.length) {
        Swal.fire("Lỗi", "Vui lòng chọn file Excel!", "error");
        return;
    }

    let file = fileInput.files[0];
    let reader = new FileReader();

    reader.onload = function (e) {
        let data = new Uint8Array(e.target.result);
        let workbook = XLSX.read(data, { type: "array" });

        let sheet = workbook.Sheets[workbook.SheetNames[0]];
        importedData = XLSX.utils.sheet_to_json(sheet);

        renderPreview(importedData);
    };

    reader.readAsArrayBuffer(file);
}

function renderPreview(data) {
    if (data.length === 0) {
        document.getElementById("previewTable").innerHTML = "<p>Không có dữ liệu.</p>";
        return;
    }

    let html = `<table class="table table-bordered">
        <thead><tr>
            <th>TenHV</th>
            <th>NgaySinh</th>
            <th>GioiTinh</th>
            <th>DienThoai</th>
            <th>DiaChi</th>
            <th>TenPH</th>
            <th>SdtPH</th>
            <th>GhiChu</th>
        </tr></thead><tbody>`;

    data.forEach(row => {
        html += `
            <tr>
                <td>${row.TenHV || ""}</td>
                <td>${row.NgaySinh || ""}</td>
                <td>${row.GioiTinh || ""}</td>
                <td>${row.DienThoai || ""}</td>
                <td>${row.DiaChi || ""}</td>
                <td>${row.TenPH || ""}</td>
                <td>${row.SdtPH || ""}</td>
                <td>${row.GhiChu || ""}</td>
            </tr>`;
    });

    html += "</tbody></table>";

    document.getElementById("previewTable").innerHTML = html;
}

function importStudents() {
    if (importedData.length === 0) {
        Swal.fire("Lỗi", "Không có dữ liệu để import!", "error");
        return;
    }

    Swal.fire({
        title: "Xác nhận",
        text: "Bạn có chắc muốn import toàn bộ học viên?",
        icon: "question",
        showCancelButton: true
    }).then(result => {
        if (result.isConfirmed) {
            fetch("/api/import/hocvien", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ data: importedData })
            })
            .then(res => res.json())
            .then(res => {
                if (res.status === "success") {
                    Swal.fire("Thành công", res.message, "success");
                } else {
                    Swal.fire("Lỗi", res.message, "error");
                }
            });
        }
    });
}
