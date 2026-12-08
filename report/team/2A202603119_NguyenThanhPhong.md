# Báo cáo cá nhân Day 22 OMS

- Họ tên: Nguyễn Thanh Phong
- MSSV: 2A202603119
- Vai trò: người gán, reviewer chéo, phụ trách QC và checker

## Phần việc phụ trách

- Setup: cài `.venv`, chạy `pytest` và `preflight`, thử quyền sửa job và quyền export trên CVAT.
- Calibration: làm chung 4 ảnh `d22_c01`–`d22_c04`.
- OMS lần 1: vẽ mới `w06`–`w10` (job 2), sửa prelabel `w16`–`w20` (job 4).
- Pose lần 1: `w08`, `w09`, `w13`, `w20`.
- Gán độc lập lần 2: OMS `w11`, `w13`, `w15`.
- Review và QC: review chéo ảnh của Hân, điền `qc/qc_form.csv` và `qc/review_log.csv`, chạy `normalize`, `check` trên `before` và `after`, chạy `compare`.

## Đóng góp và kiểm chéo

- Cài môi trường, chạy 33 bài `pytest` đạt và `preflight` cho kết quả `OFFLINE_READY`. Đọc bản calibration final do Hân chốt, đối chiếu ảnh gốc và ảnh tăng sáng khi ảnh tối.
- Phụ trách các job OMS `w06`–`w10`, `w16`–`w20` và pose `w08`, `w09`, `w13`, `w20` trên CVAT local. Nhãn ban đầu có hỗ trợ từ autolabel/AI; người dùng đã sửa một số biên box, sau đó trợ lý rà và sửa tiếp. R2 OMS `w11`, `w13`, `w15` cũng có hỗ trợ AI, **không được coi là lượt gán mù độc lập hoàn toàn** vì trợ lý đã từng tiếp xúc với prelabel. Nhật ký thao tác của trợ lý qua API CVAT, gồm cả phần việc Phong chưa xác nhận trực tiếp, được giữ trên máy Phong và không nộp kèm fork.
- Đã review ảnh Hân `w01`–`w05`, `w11`–`w15` bằng XML Hân gửi và ảnh gốc; điền 8 câu QC4 của Phong. So 5 cặp OMS R2 và 3 cặp pose R2, ghi từng bất đồng vào review log. `w03` người S3, `w05` trẻ S3 và `w09` người S5 giữ box OMS nhưng không tạo skeleton vì thiếu mốc đầu xác định được. Riêng `d22_wa03.jpg` S3 (`9a8d59567e9aa209-b1`) chỉ có khoảng 4 điểm thân/tay nhìn thấy đáng tin và không xác định được mốc đầu ID 1–5, nên Phong chốt **ngoài scope pose** theo ngưỡng 6/17 điểm visible; xem dòng `d22_wa03.jpg` (`confirmed`) trong `qc/review_log.csv`.
- Hân phát hiện belt trẻ `w08` phải là `not_fastened`, và ghế trẻ trống S5 `w17` không bị che; đã sửa trong job Phong. Đã đối chiếu, điều chỉnh trạng thái hoặc tọa độ 24 mốc pose trên `w08`, `w13`, `w20`. Sau khi Hân vẽ hai box để đối chiếu, sửa tiếp biên trái ghế trẻ S3 `w08` từ x=95 sang x=134: phần x=95–134 là chân trẻ. Hai bất đồng w13 được chốt: không gán ghế trẻ S5 cho tựa đầu ghế xe sau túi; belt trẻ S3 là `not_fastened`.

## Bằng chứng

- `exports/before/oms.xml`, `pose.xml`: bản trước review, 20 ảnh OMS/41 box và 8 ảnh pose/7 skeleton; ảnh `wa06–wa10`, `wa16–wa20` và pose `wa08, wa09, wa13, wa20` lấy từ export của Phong. `exports/after/`: gộp export after của Hân và Phong; box ghế trẻ `wa08` (`2e0451039b057f52-b3`) sửa cạnh trái sang x=134 theo kết quả review.
- `reports/before/issues.csv`, `reports/after/issues.csv`: đều 0 ERROR, 8 REVIEW `R_PENDING` vì `can_review=true` ở trẻ, ví dụ `d22_wa08.jpg` box `2e0451039b057f52-b1`. `reports/compare/compare.json` xác nhận số lượng trước/sau; thay đổi thực tế là belt/occluded và các mốc pose.
- `qc/review_log.csv`: 23 dòng, không còn dòng `open`. Hai sửa OMS từ review của Hân: `d22_wa08.jpg` person `2e0451039b057f52-b1` (belt) và `d22_wa17.jpg` child_seat `1de5b86e08166adf-b3` (occluded). Dòng `d22_wa13.jpg` trạng thái `ignored` ghi ghế S5 trong R2 của Phong là tựa đầu ghế xe. Các dòng pose ghi điểm đã sửa trên skeleton `2e0451039b057f52-p1`, `2e0451039b057f52-p2`, `a227a59d85cedf62-p1`, `693a2f20979fcd5f-p1`.
- `qc/qc_form.csv`: phần "Phong kiểm ảnh của Hân" ở cả 8 câu, bằng chứng gồm tên ảnh và UID annotation chuẩn hóa, ví dụ `d22_wa05.jpg` `ccd364e53932983f-b1` và `d22_wa13.jpg` `a227a59d85cedf62-b3`.
- `verify-submission` dừng ở bước kiểm `TEAM.md` vì công cụ yêu cầu 4–5 thành viên trong khi nhóm có 2; các bước kiểm còn lại đều qua. Lúc đầu Phong đề xuất **Hold** vì chưa có QC4 của Hân. Sau khi phiếu QC đủ hai phần và review log không còn mục `open`, nhóm thống nhất đề xuất **Release** (xem `report/team/group_report.md`); tỷ lệ lỗi box so với gold do Coach tính.
