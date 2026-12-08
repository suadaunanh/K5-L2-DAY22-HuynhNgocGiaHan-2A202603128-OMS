# Báo cáo cá nhân Day 22 OMS

- Họ tên: Huỳnh Ngọc Gia Hân
- MSSV: 2A202603128
- Vai trò: trưởng nhóm, người gán và reviewer chéo

## Phần việc phụ trách

- **Setup:** fork repo, cài `.venv` Python 3.12, cài gói `class-a-student` bằng `install-pack`. Lớp không cấp CVAT nên mình chạy CVAT local bằng Docker và tạo 4 task: OMS (20 ảnh, 4 job), Pose (8 ảnh, 2 job), OMS-R2-Han, Pose-R2-Han. Upload `work_noisy.xml` vào task OMS.
- **Calibration:** điền nhận định riêng cho 4 ảnh `d22_c01–c04`, rồi cùng Phong chốt quy ước.
- **OMS lần 1:** vẽ mới `wa01–wa05` (job 48), sửa prelabel `wa11–wa15` (job 50).
- **Pose lần 1:** `wa01, wa03, wa04, wa05` (job 52).
- **Gán độc lập lần 2:** OMS `wa08, wa17`; pose `wa08, wa13, wa20`. Làm trên CVAT của mình, không mở bản của Phong trước khi cả hai đã export.
- **Review và bàn giao:** review chéo 10 ảnh của Phong, chốt bất đồng giữa hai lượt gán, điền phiếu QC phần của mình, ghi review log, gộp export thành `exports/before` và `exports/after`, viết báo cáo nhóm, điền `TEAM.md`, kiểm và nộp bài.

## Đóng góp và kiểm chéo

**Gán nhãn.** 10 ảnh OMS với 19 box: 13 person (4 trẻ), 4 child_seat, 2 item. 3 skeleton pose (`wa01` S3, `wa03` S5, `wa04` S3), mỗi skeleton có mốc đầu và từ 9 đến 13 điểm visible.

**Sửa prelabel `wa11–wa15`.** Sửa 5 ảnh đều có lỗi:
- wa11: person gán S1, đổi sang S3; thêm person S5 bị bỏ sót.
- wa12: thùng carton bị gán `person`, đổi thành `item` S5.
- wa13: thêm trẻ sơ sinh bị bỏ sót, `child`, `can_review`.
- wa14: xóa box person trùng ở S3.
- wa15: đổi trẻ từ `adult` sang `child`; thêm `child_seat` S5.

**Kiểm chéo cho Phong.** Kiểm 10 ảnh `wa06–wa10`, `wa16–wa20` theo 8 câu QC 4 (`qc/qc_form.csv`). Phong đã gán đủ người và ghế trẻ, ghế đúng seat map. Mình yêu cầu sửa 2 thuộc tính OMS (`wa08` S3 belt, `wa17` child_seat S5 occluded) và một số điểm pose ở `wa08, wa13, wa20`.

**Một ca mình đã giải quyết: `wa13`, ghế trẻ ở S5.** Lượt R2 của Phong có thêm một `child_seat` S5 mà bản của mình không có. Mình mở ảnh và tăng sáng. Vật ở S5 là tựa đầu và lưng ghế xe bị nắng chiếu sáng, có cùng vị trí và hình dạng với tựa đầu bên S3, phía trước có một túi xách. Không có khung hay đệm của ghế trẻ. Mình giữ bản chính không có box này, ghi `ignored` kèm lý do vào review log. Cùng lúc mình thấy box túi xách của mình hẹp ở cạnh trái (IoU 0,82 so với R2) vì bỏ sót phần quai tối, nên nới box ra.

**Ca pose chưa đủ scope.** `wa03` S3, người cúi gập, chỉ thấy rõ khoảng 4/17 điểm, ghi `UNCERTAIN_SCOPE` để Phong xác nhận. `wa05` S3, trẻ trong ảnh rất tối, không định vị được mốc đầu. Cả hai giữ box OMS, không thêm skeleton, ghi issue trong CVAT job 52 và trong review log.

**Dùng AI.** Mình tham khảo trợ lý AI khi viết script tạo task CVAT, gộp bản export và so sánh hai lượt gán. AI cũng hỗ trợ mình đọc kết quả checker, hiển thị box trên ảnh để đối chiếu và lên bản nháp báo cáo. Mình viết lại báo cáo theo cách hiểu và cách diễn đạt của mình.

Khi rà soát `wa11–wa15`, AI chỉ ra một số lỗi và cập nhật một số nhãn trên CVAT theo yêu cầu của mình. Mình mở từng ảnh gốc để kiểm tra lại và tự chỉnh những nhãn cần sửa thêm.

## Bằng chứng

- `exports/before/oms.xml`, `exports/before/pose.xml`: ảnh `wa01–wa05`, `wa11–wa15` và pose `wa01, wa03, wa04, wa05` lấy từ export của mình.
- `reports/noisy/issues.csv`: lỗi prelabel `wa11` (`E_SEAT_LAYOUT`), `wa12` (`E_SCHEMA`), `wa14` (`R_DUP_SEAT`).
- `reports/before/issues.csv`: 0 ERROR; `R_PENDING` ở `wa04, wa05, wa13, wa15` là box trẻ đã bật `can_review`.
- `qc/review_log.csv`: các dòng `fixed` cho `wa11–wa15`; dòng `ignored` cho `wa13` child_seat S5; dòng pose `wa03`, `wa05`; các dòng gửi Phong cho `wa08, wa17, wa20`.
- `qc/qc_form.csv`: phần "Hân kiểm ảnh của Phong" ở cả 8 câu.
- `report/team/group_report.md`: mục "Before/after và ca khó".
