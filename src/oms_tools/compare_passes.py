"""So hai lượt gán độc lập (CVAT for images 1.1) để reviewer biết chỗ cần chốt.

OMS: ghép box theo IoU (greedy, ngưỡng 0.5), báo box chỉ có ở một lượt, khác lớp,
khác thuộc tính, khác cờ occluded và IoU dưới ngưỡng chấm (0.70 nếu cạnh ngắn
20–50 px, 0.85 nếu từ 50 px).
Pose: ghép skeleton theo (ảnh, seat), báo điểm khác trạng thái visible/occluded/
outside và điểm lệch quá dung sai (visible 5 px, occluded 20 px).

  python src/oms_tools/compare_passes.py --kind oms \
      --first work/phong/oms.xml --second work/han/r2_oms.xml --images d22_wa08.jpg d22_wa17.jpg
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from defusedxml.ElementTree import parse as safe_parse

ATTRS = ("seat", "age", "belt", "can_review")
MATCH_IOU = 0.5
TOLERANCE = {"visible": 5.0, "occluded": 20.0}


def iou(a: list[float], b: list[float]) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def required_iou(box: list[float]) -> float:
    short = min(box[2] - box[0], box[3] - box[1])
    if short >= 50:
        return 0.85
    if short >= 20:
        return 0.70
    return 0.0


def read_boxes(path: Path) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for img in safe_parse(path).getroot().findall("image"):
        boxes = []
        for b in img.findall("box"):
            attrs = {a.get("name"): (a.text or "") for a in b.findall("attribute")}
            boxes.append({
                "label": b.get("label"),
                "xy": [float(b.get(k)) for k in ("xtl", "ytl", "xbr", "ybr")],
                "occluded": b.get("occluded", "0"),
                **{k: attrs.get(k) for k in ATTRS},
            })
        out[Path(img.get("name", "")).name] = boxes
    return out


def compare_boxes(first: list[dict], second: list[dict]) -> list[str]:
    """Trả về danh sách khác biệt giữa hai lượt trên một ảnh; rỗng nghĩa là khớp."""
    diffs: list[str] = []
    used: set[int] = set()
    for a in first:
        best, best_j = 0.0, None
        for j, b in enumerate(second):
            if j not in used and (v := iou(a["xy"], b["xy"])) > best:
                best, best_j = v, j
        tag = f"{a['label']} {a.get('seat') or ''}".strip()
        if best < MATCH_IOU:
            diffs.append(f"chỉ lượt 1: {tag}")
            continue
        used.add(best_j)
        b = second[best_j]
        fields = [k for k in ("label", *ATTRS, "occluded") if a.get(k) != b.get(k)]
        for k in fields:
            diffs.append(f"{tag}: {k} {a.get(k)} ≠ {b.get(k)}")
        need = max(required_iou(a["xy"]), required_iou(b["xy"]))
        if best < need:
            diffs.append(f"{tag}: IoU {best:.2f} < {need:.2f}")
    for j, b in enumerate(second):
        if j not in used:
            diffs.append(f"chỉ lượt 2: {b['label']} {b.get('seat') or ''}".strip())
    return diffs


def read_skeletons(path: Path) -> dict[tuple[str, str], dict[int, tuple[float, float, str]]]:
    out = {}
    for img in safe_parse(path).getroot().findall("image"):
        for s in img.findall("skeleton"):
            seat = {a.get("name"): a.text for a in s.findall("attribute")}.get("seat") or ""
            points = {}
            for p in s.findall("points"):
                x, y = (float(v) for v in p.get("points").split(","))
                state = "outside" if p.get("outside") == "1" else "occluded" if p.get("occluded") == "1" else "visible"
                points[int(p.get("label"))] = (x, y, state)
            out[(Path(img.get("name", "")).name, seat)] = points
    return out


def compare_points(first: dict[int, tuple], second: dict[int, tuple]) -> list[str]:
    diffs = []
    for pid in range(1, 18):
        a, b = first.get(pid), second.get(pid)
        if a is None or b is None:
            diffs.append(f"{pid}: thiếu ở lượt {'1' if a is None else '2'}")
        elif a[2] != b[2]:
            diffs.append(f"{pid}: {a[2]} ≠ {b[2]}")
        elif a[2] != "outside" and (d := math.dist(a[:2], b[:2])) > TOLERANCE[a[2]]:
            diffs.append(f"{pid}: lệch {d:.0f}px")
    return diffs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kind", choices=("oms", "pose"), required=True)
    ap.add_argument("--first", type=Path, required=True, help="lượt 1 (bản chính)")
    ap.add_argument("--second", type=Path, required=True, help="lượt 2 (gán độc lập)")
    ap.add_argument("--images", nargs="*", help="chỉ so các ảnh này; mặc định là ảnh có ở cả hai lượt")
    args = ap.parse_args(argv)

    n_diff = 0
    if args.kind == "oms":
        first, second = read_boxes(args.first), read_boxes(args.second)
        names = args.images or sorted(set(first) & set(second))
        for name in names:
            diffs = compare_boxes(first.get(name, []), second.get(name, []))
            n_diff += len(diffs)
            print(f"{name}: " + ("khớp" if not diffs else "\n  " + "\n  ".join(diffs)))
    else:
        first, second = read_skeletons(args.first), read_skeletons(args.second)
        keys = sorted(set(first) | set(second))
        if args.images:
            keys = [k for k in keys if k[0] in args.images]
        for key in keys:
            if key not in first or key not in second:
                n_diff += 1
                print(f"{key[0]} {key[1]}: chỉ có ở lượt {'1' if key in first else '2'}")
                continue
            diffs = compare_points(first[key], second[key])
            n_diff += len(diffs)
            print(f"{key[0]} {key[1]}: " + ("khớp" if not diffs else ", ".join(diffs)))
    print(f"tổng {n_diff} khác biệt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
