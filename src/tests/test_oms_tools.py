"""Test cho công cụ bonus. Chạy: python -m pytest src/tests"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from oms_tools import compare_passes as cp  # noqa: E402
from oms_tools import merge_exports as mx  # noqa: E402

PERSON = ('<box label="person" occluded="{occ}" xtl="{x0}" ytl="{y0}" xbr="{x1}" ybr="{y1}">'
          '<attribute name="seat">{seat}</attribute><attribute name="age">{age}</attribute>'
          '<attribute name="belt">{belt}</attribute><attribute name="can_review">{cr}</attribute></box>')


def person(x0=0, y0=0, x1=100, y1=200, seat="S3", age="adult", belt="unknown", cr="false", occ="0"):
    return PERSON.format(x0=x0, y0=y0, x1=x1, y1=y1, seat=seat, age=age, belt=belt, cr=cr, occ=occ)


def write_xml(path: Path, images: dict[str, str], size=(960, 640)) -> Path:
    body = "".join(
        f'<image id="{i}" name="{name}" width="{size[0]}" height="{size[1]}">{content}</image>'
        for i, (name, content) in enumerate(images.items())
    )
    path.write_text(f'<?xml version="1.0"?><annotations><version>1.1</version>{body}</annotations>', encoding="utf-8")
    return path


OWNERS = {"d22_wa01.jpg": "han", "d22_wa02.jpg": "phong"}


# ---------- merge_exports ----------

def test_merge_takes_each_image_from_its_owner(tmp_path):
    han = write_xml(tmp_path / "han.xml", {"d22_wa01.jpg": person(seat="S3"), "d22_wa02.jpg": person(seat="S5")})
    phong = write_xml(tmp_path / "phong.xml", {"d22_wa01.jpg": "", "d22_wa02.jpg": person(seat="S3", age="child")})
    result = mx.merge({"han": han, "phong": phong}, OWNERS)
    images = {img.get("name"): img for img in result.root.findall("image")}
    assert images["d22_wa01.jpg"].find("box/attribute[@name='seat']").text == "S3"
    assert images["d22_wa02.jpg"].find("box/attribute[@name='age']").text == "child"
    assert result.counts == {"han": 1, "phong": 1}
    assert [img.get("id") for img in result.root.findall("image")] == ["0", "1"]


def test_merge_rejects_missing_owner_image(tmp_path):
    han = write_xml(tmp_path / "han.xml", {"d22_wa01.jpg": person()})
    phong = write_xml(tmp_path / "phong.xml", {})
    with pytest.raises(mx.MergeError, match="thiếu d22_wa02.jpg trong bản của phong"):
        mx.merge({"han": han, "phong": phong}, OWNERS)


def test_merge_rejects_image_outside_scope(tmp_path):
    han = write_xml(tmp_path / "han.xml", {"d22_wa01.jpg": person(), "d22_wa07.jpg": person()})
    phong = write_xml(tmp_path / "phong.xml", {"d22_wa02.jpg": person()})
    with pytest.raises(mx.MergeError, match="ngoài phạm vi: d22_wa07.jpg"):
        mx.merge({"han": han, "phong": phong}, OWNERS)


def test_merge_rejects_size_mismatch_with_manifest(tmp_path):
    han = write_xml(tmp_path / "han.xml", {"d22_wa01.jpg": person()}, size=(640, 480))
    phong = write_xml(tmp_path / "phong.xml", {"d22_wa02.jpg": person()})
    manifest = {"d22_wa01.jpg": {"width": 960, "height": 640}, "d22_wa02.jpg": {"width": 960, "height": 640}}
    with pytest.raises(mx.MergeError, match="lệch manifest"):
        mx.merge({"han": han, "phong": phong}, OWNERS, manifest)


def test_merge_rejects_duplicate_image(tmp_path):
    han = tmp_path / "han.xml"
    han.write_text('<annotations><image id="0" name="d22_wa01.jpg" width="960" height="640"/>'
                   '<image id="1" name="d22_wa01.jpg" width="960" height="640"/></annotations>', encoding="utf-8")
    phong = write_xml(tmp_path / "phong.xml", {"d22_wa02.jpg": person()})
    with pytest.raises(mx.MergeError, match="xuất hiện hai lần"):
        mx.merge({"han": han, "phong": phong}, OWNERS)


def test_merge_warns_on_empty_owner_image(tmp_path):
    han = write_xml(tmp_path / "han.xml", {"d22_wa01.jpg": ""})
    phong = write_xml(tmp_path / "phong.xml", {"d22_wa02.jpg": person()})
    result = mx.merge({"han": han, "phong": phong}, OWNERS)
    assert result.warnings == ["d22_wa01.jpg (han) chưa có annotation nào"]


def test_assignment_rejects_double_owner():
    with pytest.raises(mx.MergeError, match="cả han và phong"):
        mx.load_owners({"prefix": "d22_wa", "oms": {"han": [1], "phong": [1]}}, "oms")


def test_team_assignment_covers_scope():
    assignment = json.loads(mx.DEFAULT_ASSIGNMENT.read_text(encoding="utf-8"))
    assert len(mx.load_owners(assignment, "oms")) == 20
    pose = mx.load_owners(assignment, "pose")
    assert sorted(pose) == [f"d22_wa{n:02d}.jpg" for n in (1, 3, 4, 5, 8, 9, 13, 20)]


def test_merge_cli_writes_output(tmp_path, capsys):
    han = write_xml(tmp_path / "han.xml", {"d22_wa01.jpg": person()})
    phong = write_xml(tmp_path / "phong.xml", {"d22_wa02.jpg": person()})
    assignment = tmp_path / "a.json"
    assignment.write_text(json.dumps({"prefix": "d22_wa", "oms": {"han": [1], "phong": [2]}}), encoding="utf-8")
    out = tmp_path / "out" / "oms.xml"
    code = mx.main(["--kind", "oms", "--input", f"han={han}", "--input", f"phong={phong}",
                    "--out", str(out), "--assignment", str(assignment), "--manifest", str(tmp_path / "none")])
    assert code == 0 and out.exists()
    assert "đã gộp 2 ảnh oms" in capsys.readouterr().out


# ---------- compare_passes: OMS ----------

def boxes(xml: str, tmp_path: Path, name="a.xml"):
    return cp.read_boxes(write_xml(tmp_path / name, {"d22_wa08.jpg": xml}))["d22_wa08.jpg"]


def test_compare_identical_boxes_match(tmp_path):
    a = boxes(person(), tmp_path, "a.xml")
    assert cp.compare_boxes(a, boxes(person(), tmp_path, "b.xml")) == []


def test_compare_reports_attribute_and_occluded_differences(tmp_path):
    a = boxes(person(belt="unknown", occ="1"), tmp_path, "a.xml")
    b = boxes(person(belt="not_fastened", occ="0"), tmp_path, "b.xml")
    diffs = cp.compare_boxes(a, b)
    assert "person S3: belt unknown ≠ not_fastened" in diffs
    assert "person S3: occluded 1 ≠ 0" in diffs


def test_compare_reports_iou_below_scoring_threshold(tmp_path):
    # Hai box lệch 20 px trên cạnh 200 x 300: IoU ≈ 0.82, khớp được (≥ 0.5) nhưng dưới 0.85
    a = boxes(person(0, 0, 200, 300), tmp_path, "a.xml")
    b = boxes(person(20, 0, 220, 300), tmp_path, "b.xml")
    diffs = cp.compare_boxes(a, b)
    assert len(diffs) == 1 and diffs[0].startswith("person S3: IoU 0.82 < 0.85")


def test_compare_reports_box_only_in_one_pass(tmp_path):
    a = boxes(person(), tmp_path, "a.xml")
    b = boxes(person() + person(600, 0, 900, 300, seat="S5"), tmp_path, "b.xml")
    assert cp.compare_boxes(a, b) == ["chỉ lượt 2: person S5"]


def test_required_iou_by_short_edge():
    assert cp.required_iou([0, 0, 100, 10]) == 0.0
    assert cp.required_iou([0, 0, 100, 30]) == 0.70
    assert cp.required_iou([0, 0, 100, 60]) == 0.85


# ---------- compare_passes: pose ----------

def points(overrides: dict[int, tuple[float, float, str]] | None = None):
    base = {pid: (10.0 * pid, 10.0 * pid, "visible") for pid in range(1, 18)}
    base.update(overrides or {})
    return base


def test_compare_points_identical_match():
    assert cp.compare_points(points(), points()) == []


def test_compare_points_state_and_distance():
    second = points({2: (20.0, 20.0, "occluded"), 6: (60.0 + 8, 60.0, "visible"), 9: (0.0, 0.0, "outside")})
    first = points({9: (5.0, 5.0, "outside")})
    assert cp.compare_points(first, second) == ["2: visible ≠ occluded", "6: lệch 8px"]


def test_compare_points_occluded_uses_wider_tolerance():
    first = points({12: (120.0, 120.0, "occluded")})
    assert cp.compare_points(first, points({12: (135.0, 120.0, "occluded")})) == []
    assert cp.compare_points(first, points({12: (145.0, 120.0, "occluded")})) == ["12: lệch 25px"]


def test_read_skeletons_parses_cvat_xml(tmp_path):
    pts = "".join(f'<points label="{i}" outside="{1 if i == 17 else 0}" occluded="{1 if i == 12 else 0}" points="{i}.0,{i}.5"/>'
                  for i in range(1, 18))
    xml = f'<skeleton label="person"><attribute name="seat">S5</attribute>{pts}</skeleton>'
    sk = cp.read_skeletons(write_xml(tmp_path / "p.xml", {"d22_wa20.jpg": xml}))
    p = sk[("d22_wa20.jpg", "S5")]
    assert p[1] == (1.0, 1.5, "visible") and p[12][2] == "occluded" and p[17][2] == "outside"
