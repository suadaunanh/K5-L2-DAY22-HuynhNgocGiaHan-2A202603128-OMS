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

<!-- Điền sau khi làm xong. -->

- Đóng góp cụ thể:
- Phần đã kiểm cho Hân: ảnh `w01`–`w05`, `w11`–`w15` (QC 4), cặp độc lập `w11`, `w13`, `w15`.
- Một ca đã giải quyết: <tên ảnh, vấn đề, cách xử lý, lý do>

## Bằng chứng

<!-- Ghi tên ảnh, mã annotation, dòng trong qc/review_log.csv, mục trong group_report.md. -->

- `reports/before/issues.csv`, `reports/after/issues.csv`: 
- `reports/compare`: 
- `qc/review_log.csv`: 
- `qc/qc_form.csv`: 
