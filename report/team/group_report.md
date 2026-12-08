# Báo cáo nhóm Day 22 OMS

Nhóm 2 người: Huỳnh Ngọc Gia Hân (2A202603128) và Nguyễn Thanh Phong (2A202603119). Xem [TEAM.md](../../TEAM.md).

## Seat map và bộ dữ liệu

- **Ca và gói:** L2, ca sáng, gói `class-a-student`, 20 ảnh `d22_wa01.jpg`–`d22_wa20.jpg`. Lệnh `install-pack` kiểm SHA-256 đủ 20 ảnh và tạo `qc/pack_manifest.jsonl`.
- **Seat map:** `zoe_rear_v1` (`config/seat_maps/zoe_rear.json`). Camera nhìn hàng ghế sau Renault Zoe. S3 = trái ảnh, S4 = giữa, S5 = phải ảnh. S1, S2 là `not_present`. Ghế xác định theo vị trí hông, không theo đầu hay tay. Trong bài, mọi box `person` và `child_seat` đều ở S3 hoặc S5; không có người ngồi giữa.
- **Phạm vi:** OMS trên 20 ảnh (10 ảnh vẽ mới `wa01–wa10`, 10 ảnh sửa prelabel `wa11–wa20`). Pose 17 điểm trên 8 ảnh `wa01, wa03, wa04, wa05, wa08, wa09, wa13, wa20`. Gán độc lập lần hai: OMS `wa08, wa11, wa13, wa15, wa17`; pose `wa08, wa13, wa20`.
- **Giấy phép:** SVIRO (DFKI), CC BY-NC-SA 4.0, ảnh render tổng hợp, không phải người thật. Ảnh lớp, prelabel và file zip giữ trên máy, không đưa vào fork. CVAT chạy local trên máy từng thành viên (lớp không cấp workspace), nên ảnh không đưa lên dịch vụ ngoài.
- **Calibration:** hai người làm riêng 4 ảnh `d22_c01–c04` rồi so và chốt quy ước (ghế theo hông, trẻ trên ghế trẻ là `child` + `can_review`, belt `fastened` chỉ khi thấy dây chéo vai–hông, ghế trẻ trống vẫn gán, không gán bộ phận xe làm item). Ghi chú calibration giữ trên máy, không nộp.

## Before/after và ca khó

### Lỗi prelabel đã sửa (`wa11–wa20`)

Checker trên `work_noisy.xml` báo 3 ERROR và 1 REVIEW (`reports/noisy`). Đối chiếu ảnh tìm thêm các lỗi checker không bắt được:

| Ảnh | Lỗi prelabel                                                     | Cách xử lý                                        |
| ---- | ----------------------------------------------------------------- | ---------------------------------------------------- |
| wa11 | person gán S1 (`E_SEAT_LAYOUT`); thiếu person bên phải ảnh | Đổi S3; thêm person S5                            |
| wa12 | Thùng carton gán `person`; b2 thiếu belt (`E_SCHEMA`)      | Đổi thành `item` S5; điền belt                |
| wa13 | Thiếu trẻ sơ sinh trong ghế em bé                            | Thêm person S3 `child`, `can_review`            |
| wa14 | Hai person trùng nhau ở S3 (`R_DUP_SEAT`)                     | Ảnh chỉ có một người lớn; xóa box trùng     |
| wa15 | Trẻ trên ghế trẻ gán `adult`; thiếu `child_seat`        | Đổi `child`, `can_review`; thêm child_seat S5 |
| wa16 | Ghế trẻ trống ở S3 gán `person` adult                      | Đổi thành `child_seat` S3                       |
| wa17 | Thiếu trẻ ngồi trong ghế trẻ S3                              | Thêm person S3 `child`, `can_review`            |
| wa18 | Thiếu trẻ ngồi trong ghế trẻ S3                              | Thêm person S3 `child`, `can_review`            |
| wa19 | Ba lô gán `person` S3; b2 thiếu belt (`E_SCHEMA`)          | Đổi thành `item` S3; điền belt                |
| wa20 | Thiếu trẻ ngồi trong ghế trẻ S5                              | Thêm person S5 `child`, `can_review`            |

`wa11–wa15` do Hân sửa, `wa16–wa20` do Phong sửa. Prelabel bỏ sót 4 trẻ (wa13, wa17, wa18, wa20) và gán nhầm 3 vật thành người (wa12, wa16, wa19).

### Bản before

`exports/before/` gộp từ export CVAT của hai người bằng script gộp (mỗi ảnh lấy từ người phụ trách; phiên bản có test nằm ở `src/oms_tools/merge_exports.py`, xem `src/README.md`). Checker `reports/before`: 20 ảnh, 41 box, 7 skeleton, **0 ERROR**, 8 REVIEW đều là `R_PENDING` của box trẻ đã bật `can_review`.

### Đối chiếu hai lượt gán độc lập

**OMS** (5 ảnh): không có cặp sai lớp hay sai ghế; IoU các cặp ghép từ 0,82 đến 0,99.

| Ảnh                                 | Bất đồng                                      | Quyết định                                                                                          |
| ------------------------------------ | ------------------------------------------------ | ------------------------------------------------------------------------------------------------------ |
| wa13                                 | R2 có `child_seat` S5, bản chính không có | Giữ bản chính: vùng đó là tựa đầu và lưng ghế xe bị nắng chiếu                         |
| wa13                                 | Box túi xách S5 IoU 0,82                       | Nới cạnh trái để ôm cả quai tối                                                                |
| wa08 S3, wa13 S3, wa15 S3/S5         | `belt` unknown ↔ not_fastened                 | Vùng ngực nhìn thấy, không có dây chéo → `not_fastened`                                     |
| wa11 S3, wa15 S3, wa17 child_seat S5 | Cờ `occluded`                                 | Chỉ bật khi có vật hoặc người khác che; bị mép ảnh cắt hoặc trong bóng tối không tính |
| wa08 child_seat S3                   | Cạnh trái x=95 (bản chính) ↔ x=134 (R2)     | Đoạn x=95–134 là bàn chân trẻ thò ra ngoài ghế; box ghế chỉ ôm ghế → sửa sang x=134    |

**Pose** (3 ảnh): không có điểm đảo bên trái/phải ảnh. Khác nhau chủ yếu ở trạng thái hông 12, 13 (visible ↔ occluded) và mặt trẻ cúi đầu ở wa08 S3; một số điểm lệch 15–27 px. Nhóm thống nhất: hông người ngồi để `occluded` trừ khi thấy rõ khớp hông; điểm visible phải đặt trong ±5 px.

Toàn bộ bất đồng và trạng thái xử lý ghi trong [qc/review_log.csv](../../qc/review_log.csv).

### Pose chưa đủ scope

| Ảnh | Người                  | Lý do không có skeleton                                                                                                                                          |
| ---- | ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| wa03 | S3, người cúi gập    | Thấy rõ khoảng 4/17 điểm (vai, khuỷu tay gần camera, hai cổ tay), dưới 6 visible, mặt bị tóc che, không có mốc đầu; Phong xác nhận ngoài scope |
| wa05 | S3, trẻ trong ghế trẻ | Ảnh rất tối, không định vị được mốc đầu ID 1–5; hai điểm nghi cổ chân chưa đủ rõ                                                              |
| wa09 | S5, người cúi gập    | Đầu khuất, không có mốc đầu                                                                                                                                 |

Cả ba vẫn giữ box OMS.

### Tính độc lập của lượt R2 và việc sử dụng AI

- Lượt R2 OMS của Phong trên `wa11`, `wa13` và `wa15` có thể chịu ảnh hưởng từ prelabel vì trợ lý AI đã xem nhãn khởi tạo trước khi gán. Mức đồng thuận trên ba ảnh này vì vậy có giá trị tham khảo khi đối chiếu hai lượt.
- Cả hai thành viên dùng AI để tham khảo viết script tạo task CVAT, gộp bản export và  Khi rà soát, nhóm dùng kết quả checker và ảnh có box để xác định các ca cần đối chiếu với ảnh gốc. Dùng AI để tham khảo giải thích cảnh báo, gợi ý các lỗi cần xem lại và soạn nháp một số đoạn báo cáo và tự sửa lại theo ý của mình

## QC và quyết định bàn giao

- Phiếu QC 4: [qc/qc_form.csv](../../qc/qc_form.csv). Hân kiểm ảnh của Phong, Phong kiểm ảnh của Hân.
- Review log: [qc/review_log.csv](../../qc/review_log.csv).
- So sánh before/after: `reports/compare`.

**Quyết định đề xuất: Release.**

**Căn cứ:**

- **Checker bản after** (`reports/after`): 20 ảnh, 41 box, 7 skeleton, **0 ERROR**. 8 REVIEW đều là `R_PENDING` của 8 box trẻ đã bật `can_review` (wa04, wa05, wa08, wa13, wa15, wa17, wa18, wa20); nhóm đã mở ảnh và xác nhận cả 8 là trẻ ngồi trong ghế trẻ. Không có `E_SEAT_LAYOUT`, `R_DUP_SEAT`, `R_SMALL_ITEM` hay lỗi ID pose.
- **Phiếu QC 4:** cả 8 câu `yes`, mỗi câu có bằng chứng từ hai người (Hân kiểm ảnh Phong, Phong kiểm ảnh Hân) kèm tên ảnh và ID annotation.
- **Review log:** 23 dòng, không còn dòng `open`. Mọi bất đồng giữa hai lượt gán độc lập đã được chốt và sửa trong bản after.
- **Không có trẻ bị bỏ sót hoặc gán sai thành người lớn** trong bản after: 4 trẻ prelabel bỏ sót và 1 trẻ gán `adult` đều đã sửa. Đây là điều kiện Rework quan trọng nhất trong rubric.
- **Before → after** (`reports/compare`): số box và skeleton giữ nguyên; thay đổi là thuộc tính (`belt`, `occluded`), biên box (túi xách wa13, ghế trẻ wa08) và vị trí, trạng thái điểm pose.

**Giới hạn nhóm ghi nhận:**

- Tỷ lệ lỗi box so với gold của ca do Coach tính; nhóm không có gold nên Release là đề xuất dựa trên checker, QC và review.
- `belt` không có gold; nhóm điền theo phần nhìn thấy, phần lớn là `not_fastened`, các ca tối hoặc bị che là `unknown`.
- Ba người chưa đủ scope pose (wa03 S3, wa05 S3, wa09 S5) không có skeleton, lý do ghi ở trên và trong review log.
- Lượt R2 OMS của Phong không hoàn toàn độc lập (xem mục trên).

## Phân công và lệnh chạy lại

Phân công chi tiết trong [TEAM.md](../../TEAM.md). Tóm tắt: Hân gán OMS `wa01–05, wa11–15`, pose `wa01, 03, 04, 05`, R2 OMS `wa08, wa17` và R2 pose `wa08, wa13, wa20`. Phong gán OMS `wa06–10, wa16–20`, pose `wa08, 09, 13, 20`, R2 OMS `wa11, wa13, wa15`. Hai người review chéo ảnh của nhau.

Lệnh chạy lại từ gốc repo, trong `.venv` Python 3.12:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m oms_lab preflight --config config/lab.yaml
python -m oms_lab install-pack --pack "../class-a-student"

# Prelabel
python -m oms_lab normalize --input data/prelabels/work_noisy.xml --manifest work/images.jsonl --out work/noisy
python -m oms_lab check --input work/noisy --out reports/noisy --config config/lab.yaml

# Before / after
python -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
python -m oms_lab check --input work/before --out reports/before --config config/lab.yaml
python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml
python -m oms_lab compare --before reports/before --after reports/after --out reports/compare

# Nộp bài
python -m oms_lab strip-metadata
python -m oms_lab verify-submission
```

Ghi chú: nhóm 2 người . `verify-submission` dừng ở bước kiểm số thành viên (yêu cầu 4–5); các bước còn lại (manifest, phiếu QC, review log, schema bốn XML) nhóm kiểm riêng và đều qua.
