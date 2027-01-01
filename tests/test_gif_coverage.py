"""Synthetic GIFs only. Byte differences and playback differences are separate."""

from __future__ import annotations

import json
import shutil
import subprocess
from io import BytesIO

import pytest
from PIL import Image

from pymo.image_content import displayed_pixel_hash


def animation(*, colors=("red", "blue", "green"), **options):
    frames = [Image.new("RGB", (5, 4), color) for color in colors]
    output = BytesIO()
    frames[0].save(
        output, format="GIF", save_all=True, append_images=frames[1:], **options
    )
    return output.getvalue()


def pixels(path, data):
    path.write_bytes(data)
    with path.open("rb") as stream:
        return displayed_pixel_hash(stream.fileno())


@pytest.mark.parametrize(
    "change",
    [
        {"duration": [20, 70, 50]},
        {"loop": 0},
        {"loop": 2},
        {"disposal": [1, 2, 1]},
        {"disposal": [1, 3, 1]},
        {"disposal": [1, 0, 1]},
        {"colors": ("red", "green", "blue")},
        {"colors": ("red", "blue", "purple")},
    ],
)
def test_animation_binds_order_late_pixels_and_controls(tmp_path, change):
    path = tmp_path / "test.gif"
    opts = {"duration": [20, 30, 50], "disposal": 1}
    a = pixels(path, animation(**opts))
    assert a != pixels(path, animation(**(opts | change)))
    assert a == pixels(path, animation(comment=b"note", **opts))


def test_static_matches_still_but_never_just_frame_one(tmp_path):
    path = tmp_path / "image"
    single = pixels(path, animation(colors=("red",)))
    buf = BytesIO()
    Image.new("RGB", (5, 4), "red").save(buf, format="PNG")
    assert single == pixels(path, buf.getvalue())
    assert single != pixels(path, animation())


@pytest.mark.parametrize("args", [(), ("--full",)])
@pytest.mark.parametrize(
    "damage", ["missing-trailer", "short-last-frame", "bad-last-frame", "after-trailer"]
)
def test_invalid_animation_cannot_supply_health_or_pixels(
    tmp_path, run_script, args, damage
):
    data = animation()
    # Damage only the final image descriptor or its data, leaving frame one intact.
    invalid = {
        "missing-trailer": data[:-1],
        "short-last-frame": data[:-6],
        "bad-last-frame": data[:-4] + b"\xff\xff\x00;",
        "after-trailer": data + b"junk",
    }[damage]
    path = tmp_path / "unknown.gif"
    with pytest.raises((ValueError, OSError)):
        pixels(path, invalid)
    report = run_script("validate.py", tmp_path, "--json", *args)
    assert report.returncode == 1, report.stdout + report.stderr
    assert json.loads(report.stdout)["health"]["files_with_errors"] == 1
    assert path.read_bytes() == invalid


def test_valid_animation_works_through_cache_preview_apply_and_undo(
    tmp_path, run_script
):
    pics = tmp_path / "pics"
    pics.mkdir()
    before = {
        "one.gif": animation(loop=0),
        "two.GIF": animation(loop=0, comment=b"note"),
        "three.gif": animation(loop=1),
    }
    for name, data in before.items():
        (pics / name).write_bytes(data)
    for args in [(), ("--apply",)]:
        result = run_script("find_image_duplicates.py", tmp_path, "--summary", *args)
        assert result.returncode == 0, result.stdout + result.stderr
        assert "3 compared, 0 skipped" in result.stdout
        assert "1 duplicate(s) from 1 group(s)" in result.stdout
        assert all(name not in result.stdout + result.stderr for name in before)
    assert (pics / "three.gif").read_bytes() == before["three.gif"]
    assert len(list((tmp_path / "dups" / "pics").iterdir())) == 1
    assert (
        run_script("find_image_duplicates.py", tmp_path, "--undo", "--apply").returncode
        == 0
    )
    assert {p.name: p.read_bytes() for p in pics.iterdir()} == before


def test_animation_correction_and_standard_rename_round_trip(tmp_path, run_script):
    root = tmp_path / "collection"
    pics = root / "pics"
    pics.mkdir(parents=True)
    (root / "vids").mkdir()
    source = pics / "sample.jpg"
    data = animation(loop=0, duration=50)
    source.write_bytes(data)
    target = source.with_suffix(".gif")
    for command in ["correct_extensions.py", "rename_media.py"]:
        original = next(pics.iterdir())
        preview = run_script(command, root)
        assert preview.returncode == 0 and original.read_bytes() == data
        applied = run_script(command, root, "--apply")
        assert applied.returncode == 0, applied.stdout + applied.stderr
        name = next(pics.iterdir())
        assert (
            name == target
            if command == "correct_extensions.py"
            else name.name.startswith("collection__image_")
        )
        assert name.suffix == ".gif" and name.read_bytes() == data
    for command in ["rename_media.py", "correct_extensions.py"]:
        assert run_script(command, root, "--undo", "--apply").returncode == 0
    assert source.read_bytes() == data


def test_truncated_animation_cannot_authorize_correction(tmp_path, run_script):
    path = tmp_path / "bad.jpg"
    data = animation()[:-1]
    path.write_bytes(data)
    result = run_script("correct_extensions.py", tmp_path, "--apply")
    assert result.returncode == 0
    assert path.read_bytes() == data and not path.with_suffix(".gif").exists()


@pytest.mark.parametrize("mode", ["user-input", "unknown-app"])
def test_unassessed_controls_are_never_approved(tmp_path, run_script, mode):
    path = tmp_path / "sample.jpg"
    data = animation(loop=0, duration=20)
    if mode == "user-input":
        index = data.index(b"\x21\xf9\x04") + 3
        data = data[:index] + bytes([data[index] | 2]) + data[index + 1 :]
    else:
        data = data.replace(b"NETSCAPE2.0", b"UNKNOWNS1.0")
    with pytest.raises(ValueError, match="unsupported GIF"):
        pixels(path, data)
    report = run_script("validate.py", tmp_path, "--json", "--show-files")
    assert report.returncode == 0
    assert "unsupported_image_format" in {
        f["code"] for f in json.loads(report.stdout)["finding_files"]
    }
    assert run_script("correct_extensions.py", tmp_path, "--apply").returncode == 0
    assert path.read_bytes() == data


def test_minimum_code_width_and_required_end_code(tmp_path):
    # One pixel, two palette entries. Codes 4 (clear), 0 (pixel), 5 (end).
    header = bytes.fromhex(
        "47494638396101000100800000000000ffffff2c00000000010001000002"
    )
    path = tmp_path / "small.gif"
    valid = header + b"\x02\x44\x01\x00;"
    assert pixels(path, valid) == pixels(path, header + b"\x01\x44\x01\x01\x00;")
    for payload in [b"\x01\x04", b"\x02\x54\x01", b"\x02\x04\x0a", b"\x03\x44\x01\xff"]:
        with pytest.raises(ValueError):
            pixels(path, header + payload + b"\x00;")


def test_ffmpeg_variable_width_and_block_boundaries(tmp_path):
    executable = shutil.which("ffmpeg")
    if not executable:
        pytest.skip("FFmpeg not installed")
    path = tmp_path / "generated.gif"
    subprocess.run(
        [
            executable,
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "testsrc2=size=256x144:rate=10:duration=1.5",
            str(path),
        ],
        check=True,
        timeout=30,
    )
    with path.open("rb") as stream:
        assert displayed_pixel_hash(stream.fileno())


def test_transparent_partial_frames_are_composited(tmp_path):
    first = Image.new("RGBA", (12, 8), "red")
    second = first.copy()
    second.putpixel((6, 4), (0, 0, 255, 255))
    last = second.copy()
    last.putpixel((5, 3), (0, 255, 0, 255))
    path = tmp_path / "transparent.gif"

    def render(comment):
        buf = BytesIO()
        first.save(
            buf,
            format="GIF",
            save_all=True,
            append_images=[second, last],
            loop=0,
            disposal=[1, 3, 1],
            duration=30,
            comment=comment,
        )
        return pixels(path, buf.getvalue())

    baseline = render(b"one")
    assert baseline == render(b"two")
    last.putpixel((5, 3), (0, 0, 0, 0))
    assert baseline != render(b"two")


def test_protected_animation_needs_every_frame_and_trailer(tmp_path, run_script):
    payload = animation(duration=[10, 30, 60], loop=0)
    (tmp_path / "clip.HEIF").write_bytes(payload)
    damaged = tmp_path / "bad.heic"
    damaged.write_bytes(payload[:-1])
    result = run_script("correct_extensions.py", tmp_path, "--apply")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "could not be inspected conclusively" in result.stdout
    assert (tmp_path / "clip.gif").read_bytes() == payload
    assert damaged.read_bytes() == payload[:-1] and not (tmp_path / "bad.gif").exists()
