# Công cụ bonus: gộp export và so hai lượt gán

Nhóm 2 người, mỗi người chạy CVAT local riêng (lớp không cấp workspace chung). Vì vậy nhóm cần hai việc mà `oms_lab` không làm:

1. **Gộp** export CVAT của hai máy thành một `oms.xml` và một `pose.xml`, mỗi ảnh lấy từ đúng người phụ trách.
2. **So** lượt gán chính với lượt gán độc lập để reviewer biết chỗ cần chốt, trước khi ghi `qc/review_log.csv`.

| Tệp | Việc |
|---|---|
| `oms_tools/merge_exports.py` | Gộp XML theo `assignment.json`. Dừng nếu thiếu ảnh, có ảnh ngoài phạm vi, ảnh trùng hoặc kích thước lệch manifest. Cảnh báo ảnh của người phụ trách chưa có annotation. |
| `oms_tools/compare_passes.py` | OMS: ghép box theo IoU (greedy, ngưỡng 0,5), báo box chỉ có ở một lượt, khác lớp, khác `seat/age/belt/can_review`, khác `occluded`, và IoU dưới ngưỡng chấm của rubric (0,70 hoặc 0,85 theo cạnh ngắn). Pose: ghép skeleton theo (ảnh, seat), báo điểm khác trạng thái và điểm lệch quá dung sai của guideline (visible 5 px, occluded 20 px). |
| `oms_tools/assignment.json` | Bảng phân công ảnh OMS và pose của nhóm. |
| `tests/test_oms_tools.py` | 18 test trên XML tổng hợp nhỏ, không cần ảnh lớp. |

## Lệnh chạy lại

Từ gốc repo, trong `.venv` (Python 3.12, chỉ dùng thư viện trong `requirements.txt`):

```bash
python -m pytest src/tests

# Gộp bản after (đầu vào: export cấp task của từng người, giữ trên máy)
python src/oms_tools/merge_exports.py --kind oms \
    --input han=work/han/after/oms.xml --input phong=work/phong/after/oms.xml --out exports/after/oms.xml
python src/oms_tools/merge_exports.py --kind pose \
    --input han=work/han/after/pose.xml --input phong=work/phong/after/pose.xml --out exports/after/pose.xml
python -m oms_lab strip-metadata

# So lượt chính với lượt độc lập
python src/oms_tools/compare_passes.py --kind oms  --first work/phong/oms.xml  --second work/han/r2_oms.xml   --images d22_wa08.jpg d22_wa17.jpg
python src/oms_tools/compare_passes.py --kind oms  --first work/han/oms.xml    --second work/phong/r2_oms.xml --images d22_wa11.jpg d22_wa13.jpg d22_wa15.jpg
python src/oms_tools/compare_passes.py --kind pose --first work/phong/pose.xml --second work/han/r2_pose.xml  --images d22_wa08.jpg d22_wa13.jpg d22_wa20.jpg
```

Các tệp trong `work/` là export CVAT của từng thành viên. Chúng nằm ngoài fork theo quy định dữ liệu; để chạy lại, đặt export của mình vào cùng đường dẫn.

## Kết quả trên bộ ảnh ca sáng

- **Gộp:** 20 ảnh OMS (10 Hân, 10 Phong, 41 box) và 8 ảnh pose (7 skeleton). Sau `normalize`, box và pose của bản gộp giống hệt `exports/after` đã nộp. Công cụ cảnh báo `wa05` và `wa09` không có skeleton; cả hai là ca chưa đủ scope đã ghi trong review log.
- **So OMS** trên 5 ảnh gán độc lập: 9 khác biệt. `wa13` có `child_seat` S5 chỉ ở lượt 2 và box túi xách IoU 0,82 < 0,85; 4 khác biệt `belt`; 3 khác biệt `occluded`. Mỗi khác biệt có một dòng quyết định trong `qc/review_log.csv`.
- **So pose** trên 3 ảnh, 4 skeleton: 54 khác biệt trước review, chủ yếu trạng thái hông 12, 13 và điểm lệch 6–27 px. Không có điểm đảo bên trái/phải ảnh.

## Người review đối chiếu với ảnh thế nào

Công cụ chỉ chỉ ra chỗ hai lượt khác nhau; nó không biết lượt nào đúng. Với mỗi khác biệt, người review mở ảnh gốc (tăng sáng khi tối) và quyết định theo `docs/GUIDELINE.md`. Ví dụ `wa13`: lượt 2 có `child_seat` S5, nhưng ảnh cho thấy đó là tựa đầu ghế xe bị nắng chiếu, nên giữ lượt 1 (`ignored` trong review log).

## Giới hạn

- Khi hai lượt cùng sai, công cụ không phát hiện được. Nó cũng không tìm người bị bỏ sót nếu cả hai lượt cùng bỏ sót.
- Cặp box có IoU từ 0,85 trở lên không bị báo. Ghế trẻ `wa08` (cạnh trái x=95 ở lượt 1, x=134 ở lượt 2, IoU 0,86) không bị báo; người review phát hiện bằng mắt rằng đoạn x=95–134 là bàn chân trẻ.
- Ghép box greedy theo IoU có thể ghép sai khi nhiều box chồng nhau gần như hoàn toàn (ví dụ trẻ nằm trong ghế trẻ), nhưng chỉ ghép cặp có IoU ≥ 0,5.
- Lượt R2 OMS của Phong không hoàn toàn độc lập (xem báo cáo nhóm), nên mức đồng thuận trên `wa11, wa13, wa15` chỉ có giá trị tham khảo.

## Nguồn mã

Hai công cụ và bộ test do trợ lý AI (Claude) viết theo yêu cầu của nhóm. Nhóm chạy công cụ trên dữ liệu thật, đối chiếu kết quả với ảnh và với `oms_lab normalize`, và chịu trách nhiệm về cách dùng kết quả trong review.
