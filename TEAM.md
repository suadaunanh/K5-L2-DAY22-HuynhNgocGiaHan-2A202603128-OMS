# Nhóm Day 22 OMS

## Thông tin nhóm

- Tên nhóm: HuynhNgocGiaHan-2A202603128
- Level và ca: L2, ca <sáng (class-a) / chiều (class-b)>
- Mã gói đề: <class-a-student / class-b-student>
- URL fork: https://github.com/suadaunanh/K5-L2-DAY22-HuynhNgocGiaHan-2A202603128-OMS

## Thành viên

| STT | Họ tên | MSSV | Vai trò và phần việc |
|---:|---|---|---|
| 1 | Huỳnh Ngọc Gia Hân | 2A202603128 | Trưởng nhóm, người gán và reviewer chéo. Setup gói ca, tạo task CVAT, upload prelabel. OMS lần 1: `w01–w05` (vẽ mới), `w11–w15` (sửa prelabel). Pose lần 1: `w01, w03, w04, w05`. Gán độc lập lần 2: OMS `w08, w17`, pose `w08, w13, w20`. Review chéo ảnh của Phong, viết `group_report.md`, chạy `strip-metadata`, `verify-submission`, tạo tag và nộp. |
| 2 | Nguyễn Thanh Phong | 2A202603119 | Người gán, reviewer chéo và phụ trách QC. Cài môi trường, chạy `pytest` và `preflight`, thử quyền CVAT. OMS lần 1: `w06–w10` (vẽ mới), `w16–w20` (sửa prelabel). Pose lần 1: `w08, w09, w13, w20`. Gán độc lập lần 2: OMS `w11, w13, w15`. Review chéo ảnh của Hân, điền `qc/qc_form.csv`, `qc/review_log.csv`, chạy `normalize`, `check`, `compare`. |
| 3 | | | |
| 4 | | | |
| 5 | | | |

Giữ các cột của bảng để lệnh tự kiểm đối chiếu MSSV. Nhóm 4 người để trống hàng số 5. Mỗi thành viên nộp một [báo cáo cá nhân](report/team/MSSV_HoTen.md). Trưởng nhóm kiểm danh sách thành viên, báo cáo và tag trước khi nộp.

Calibration `c01–c04` làm chung cả nhóm. Các cặp gán độc lập được hai người cùng đối chiếu và ghi bất đồng vào `qc/review_log.csv`.
