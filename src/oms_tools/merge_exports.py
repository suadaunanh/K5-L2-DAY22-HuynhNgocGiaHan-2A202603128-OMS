"""Gộp export CVAT for images 1.1 của nhiều người thành một XML theo bảng phân công.

Mỗi ảnh lấy annotation từ đúng người phụ trách ảnh đó. Dừng nếu thiếu ảnh,
có ảnh ngoài phạm vi, ảnh trùng, hoặc kích thước lệch manifest.

  python src/oms_tools/merge_exports.py --kind oms \
      --input han=work/han/after/oms.xml --input phong=work/phong/after/oms.xml \
      --out exports/after/oms.xml
"""
from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

from defusedxml.ElementTree import parse as safe_parse

DEFAULT_ASSIGNMENT = Path(__file__).with_name("assignment.json")


class MergeError(ValueError):
    """Đầu vào không gộp được; thông báo liệt kê mọi vấn đề."""


@dataclass
class MergeResult:
    root: ET.Element
    counts: dict[str, int]
    n_shapes: int
    warnings: list[str] = field(default_factory=list)


def load_owners(assignment: dict, kind: str) -> dict[str, str]:
    """Trả về {tên ảnh: người phụ trách} cho kind 'oms' hoặc 'pose'."""
    prefix = assignment["prefix"]
    owners: dict[str, str] = {}
    for who, nums in assignment[kind].items():
        for num in nums:
            name = f"{prefix}{num:02d}.jpg"
            if name in owners:
                raise MergeError(f"{name} được giao cho cả {owners[name]} và {who}")
            owners[name] = who
    return owners


def read_images(path: Path) -> tuple[ET.Element, dict[str, ET.Element]]:
    root = safe_parse(path).getroot()
    images: dict[str, ET.Element] = {}
    for img in root.findall("image"):
        name = Path(img.get("name", "")).name
        if name in images:
            raise MergeError(f"{path}: ảnh {name} xuất hiện hai lần")
        images[name] = img
    return root, images


def load_manifest(path: Path | None) -> dict[str, dict]:
    if path is None or not path.exists():
        return {}
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    return {row["file_name"]: row for row in rows}


def merge(inputs: dict[str, Path], owners: dict[str, str], manifest: dict[str, dict] | None = None) -> MergeResult:
    """Gộp các XML trong inputs ({người: đường dẫn}) theo owners."""
    manifest = manifest or {}
    missing_people = sorted(set(owners.values()) - set(inputs))
    if missing_people:
        raise MergeError(f"thiếu XML của: {', '.join(missing_people)}")

    parsed = {who: read_images(path) for who, path in inputs.items()}
    problems: list[str] = []
    warnings: list[str] = []
    for who, (_, imgs) in parsed.items():
        extra = sorted(set(imgs) - set(owners))
        if extra:
            problems.append(f"bản của {who} có ảnh ngoài phạm vi: {', '.join(extra)}")

    merged = []
    for name in sorted(owners):
        who = owners[name]
        img = parsed[who][1].get(name)
        if img is None:
            problems.append(f"thiếu {name} trong bản của {who}")
            continue
        row = manifest.get(name)
        size = (int(float(img.get("width", 0))), int(float(img.get("height", 0))))
        if row and size != (row["width"], row["height"]):
            problems.append(f"{name}: kích thước {size[0]}x{size[1]} lệch manifest {row['width']}x{row['height']}")
        if len(img) == 0:
            warnings.append(f"{name} ({who}) chưa có annotation nào")
        merged.append((name, who, img))
    if problems:
        raise MergeError("\n".join(problems))

    template = parsed[owners[merged[0][0]]][0]
    out = ET.Element(template.tag, dict(template.attrib))
    for child in template:
        if child.tag != "image":
            out.append(child)
    for idx, (name, _, img) in enumerate(merged):
        new = ET.SubElement(out, "image", {**img.attrib, "id": str(idx), "name": name})
        new.extend(list(img))
    counts = {who: sum(1 for _, w, _ in merged if w == who) for who in inputs}
    return MergeResult(out, counts, sum(len(img) for _, _, img in merged), warnings)


def write(result: MergeResult, out: Path) -> None:
    ET.indent(result.root)
    out.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(result.root).write(out, encoding="utf-8", xml_declaration=True)


def _parse_inputs(values: list[str]) -> dict[str, Path]:
    inputs = {}
    for value in values:
        who, sep, path = value.partition("=")
        if not sep or not who or not path:
            raise MergeError(f"--input cần dạng ten=duong_dan.xml, nhận được: {value}")
        inputs[who] = Path(path)
    return inputs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kind", choices=("oms", "pose"), required=True)
    ap.add_argument("--input", action="append", required=True, help="ten=duong_dan.xml, lặp lại cho từng người")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--assignment", type=Path, default=DEFAULT_ASSIGNMENT)
    ap.add_argument("--manifest", type=Path, default=Path("work/images.jsonl"))
    args = ap.parse_args(argv)
    try:
        owners = load_owners(json.loads(args.assignment.read_text(encoding="utf-8")), args.kind)
        result = merge(_parse_inputs(args.input), owners, load_manifest(args.manifest))
    except MergeError as exc:
        print("KHÔNG GỘP:", exc, sep="\n", file=sys.stderr)
        return 1
    write(result, args.out)
    for w in result.warnings:
        print("CẢNH BÁO:", w)
    parts = ", ".join(f"{n} {who}" for who, n in result.counts.items())
    print(f"đã gộp {sum(result.counts.values())} ảnh {args.kind} ({parts}, {result.n_shapes} shape) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
