"""Tests for the utils export toolbox API."""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import utils


class FakeConfig:
    def __init__(self) -> None:
        self.pixel_width = 854
        self.pixel_height = 480
        self.frame_rate = 15
        self.frame_width = 14.222222222222221
        self.frame_height = 8.0
        self.background_color = "#000000"
        self.video_encoder_options: dict = {"crf": "28"}
        self.media_dir = "/somewhere"
        self.log_to_file = True


def test_apply_export_sets_every_field_and_clears_encoder_options(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["manim", "render"])
    config = FakeConfig()
    params = utils.ExportParams(
        pixels=(1440, 1080), fps=30, frame=utils.FRAME_WIDE_4_3,
        background=utils.PAPER, encoder_options=utils.H264_SLOW,
    )
    utils.apply_export(params, scene_dir=Path("/tmp/scene"), config=config)
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == (1440, 1080, 30)
    assert (config.frame_width, config.frame_height) == utils.FRAME_WIDE_4_3
    assert config.background_color == utils.PAPER
    assert config.video_encoder_options == {"crf": "18", "preset": "slow"}
    assert config.media_dir == "/tmp/scene/media"
    assert config.log_to_file is False


def test_apply_export_leaves_frame_background_media_and_respects_media_dir(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["manim", "render", "--media_dir", "/elsewhere"])
    config = FakeConfig()
    config.media_dir = "/elsewhere"
    utils.apply_export(utils.ExportParams(pixels=(1920, 1080), fps=30), scene_dir=Path("/tmp/scene"), config=config)
    assert (config.frame_width, config.frame_height) == (14.222222222222221, 8.0)
    assert config.background_color == "#000000"
    assert config.video_encoder_options == {}
    assert config.media_dir == "/elsewhere"


def test_apply_export_isolate_media_and_media_dir_equals_form(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["manim", "render"])
    config = FakeConfig()
    utils.apply_export(
        utils.ExportParams(pixels=(1440, 1080), fps=30, isolate_media=True),
        scene_dir=Path("/tmp/scene"), config=config,
    )
    media = Path(config.media_dir)
    assert media.parent == Path("/tmp/scene/media")
    assert media.name.startswith("run-")

    monkeypatch.setattr(sys, "argv", ["manim", "render", "--media_dir=/elsewhere"])
    config = FakeConfig()
    config.media_dir = "/elsewhere"
    utils.apply_export(
        utils.ExportParams(pixels=(1440, 1080), fps=30, isolate_media=True),
        scene_dir=Path("/tmp/scene"), config=config,
    )
    assert config.media_dir == "/elsewhere"


def test_apply_export_isolate_media_is_stable_across_reapply(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "argv", ["manim", "render"])
    config = FakeConfig()
    params = utils.ExportParams(pixels=(1920, 1440), fps=30, isolate_media=True)
    utils.apply_export(params, scene_dir=tmp_path, config=config)
    first = config.media_dir
    utils.apply_export(params, scene_dir=tmp_path, config=config)
    assert config.media_dir == first
    assert Path(first).parent == (tmp_path / "media").resolve()
    assert Path(first).name.startswith("run-")

    monkeypatch.setattr(sys, "argv", ["manim", "render", "--media_dir=/tmp/x"])
    config = FakeConfig()
    config.media_dir = "/tmp/x"
    utils.apply_export(params, scene_dir=tmp_path, config=config)
    assert config.media_dir == "/tmp/x"


def test_scene_export_active_switches_on_scene_or_generic_env(monkeypatch):
    delivery = utils.ExportParams(pixels=(1440, 1080), fps=30)
    preview = utils.ExportParams(pixels=(960, 720), fps=15)
    entry = utils.SceneExport(source="s.py", output="o.mp4", delivery=delivery, preview=preview, preview_env="X_PREVIEW")
    monkeypatch.delenv("X_PREVIEW", raising=False)
    monkeypatch.delenv("MANIM_EXPORT_PREVIEW", raising=False)
    assert entry.active() == delivery
    monkeypatch.setenv("X_PREVIEW", "1")
    assert entry.active() == preview
    monkeypatch.setenv("X_PREVIEW", "0")
    monkeypatch.setenv("MANIM_EXPORT_PREVIEW", "1")
    assert entry.active() == preview
    plain = utils.SceneExport(source="s.py", output="o.mp4", delivery=delivery)
    assert plain.active() == delivery


def test_render_command_shape():
    params = utils.ExportParams(pixels=(1440, 1080), fps=30)
    command = utils.render_command(Path("src.py"), "Scene", params, media_dir=Path("/m"), raw_name="raw")
    assert command[:6] == [sys.executable, "-B", "-m", "manim", "render", "--renderer"]
    assert "--disable_caching" in command
    assert command[command.index("--media_dir") + 1] == "/m"
    assert command[command.index("-r") + 1] == "1440,1080"
    assert command[command.index("--fps") + 1] == "30"
    assert command[command.index("-o") + 1] == "raw"
    assert command[-2:] == ["src.py", "Scene"]


def test_encode_command_delivery_modes():
    raw, out = Path("raw.mp4"), Path("out.mp4")
    assert utils.encode_command(raw, out, utils.ExportParams((10, 10), 30, delivery="copy")) is None
    stream = utils.encode_command(raw, out, utils.ExportParams((10, 10), 30, delivery="streamcopy"))
    assert stream[:5] == ["ffmpeg", "-y", "-v", "error", "-i"]
    assert "-c:v" in stream and stream[stream.index("-c:v") + 1] == "copy"
    assert "-crf" not in stream
    assert "-an" in stream and stream[-3:] == ["-movflags", "+faststart", "out.mp4"]
    reencode = utils.encode_command(raw, out, utils.ExportParams((10, 10), 30, delivery="reencode"))
    assert reencode[reencode.index("-c:v") + 1] == "libx264"
    assert reencode[reencode.index("-crf") + 1] == "18"
    assert reencode[reencode.index("-preset") + 1] == "slow"
    assert reencode[reencode.index("-pix_fmt") + 1] == "yuv420p"
    with_audio = utils.encode_command(raw, out, utils.ExportParams((10, 10), 30, delivery="streamcopy", audio=True, faststart=False))
    assert "-an" not in with_audio and "-movflags" not in with_audio
    with pytest.raises(ValueError):
        utils.encode_command(raw, out, utils.ExportParams((10, 10), 30, delivery="bogus"))


def test_export_video_copy_dry_run_and_real(tmp_path, monkeypatch):
    media = tmp_path / "media"
    output = tmp_path / "out" / "final.mp4"
    params = utils.ExportParams((10, 10), 30, delivery="copy")
    dry = utils.export_video(Path("s.py"), "Scene", params, output=output, cwd=tmp_path, media_dir=media, dry_run=True)
    assert len(dry) == 2 and dry[0][:4] == [sys.executable, "-B", "-m", "manim"]
    assert dry[1][:2] == ["cp", f"<newest Scene.mp4 under {media}>"]
    assert not media.exists()

    rendered = media / "videos" / "s" / "1080p30" / "Scene.mp4"
    rendered.parent.mkdir(parents=True)
    rendered.write_bytes(b"raw-bytes")
    partial = media / "videos" / "s" / "1080p30" / "partial_movie_files" / "Scene" / "Scene.mp4"
    partial.parent.mkdir(parents=True)
    partial.write_bytes(b"partial")
    calls = []

    def fake_run(command, **kwargs):
        calls.append((command, kwargs))

    monkeypatch.setattr(utils.subprocess, "run", fake_run)
    commands = utils.export_video(
        Path("s.py"), "Scene", params, output=output, cwd=tmp_path, media_dir=media,
        preview=True, env_key="MY_PREVIEW",
    )
    assert len(commands) == 2
    assert commands[1] == ["cp", str(rendered), str(output)]
    assert output.read_bytes() == b"raw-bytes"
    assert calls[0][1]["env"]["MANIM_EXPORT_PREVIEW"] == "1"
    assert calls[0][1]["env"]["MY_PREVIEW"] == "1"
    assert calls[0][1]["env"]["PYTHONDONTWRITEBYTECODE"] == "1"


def test_export_video_missing_raw_raises(tmp_path, monkeypatch):
    monkeypatch.setattr(utils.subprocess, "run", lambda command, **kwargs: SimpleNamespace(returncode=0))
    (tmp_path / "media").mkdir()
    with pytest.raises(FileNotFoundError):
        utils.export_video(
            Path("s.py"), "Scene", utils.ExportParams((10, 10), 30),
            output=tmp_path / "o.mp4", cwd=tmp_path, media_dir=tmp_path / "media",
        )


def test_stack_videos_builds_vstack_with_params(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(utils.subprocess, "run", lambda command, **kwargs: calls.append(command))
    params = utils.ExportParams((1920, 1440), fps=30, delivery="reencode")
    command = utils.stack_videos("top.mp4", "bottom.mp4", tmp_path / "out.mp4", params=params, dry_run=True)
    assert calls == []
    assert "vstack=inputs=2" in command[command.index("-filter_complex") + 1]
    assert command[command.index("-r") + 1] == "30"
    assert command[command.index("-crf") + 1] == "18"
    assert command[command.index("-preset") + 1] == "slow"
    assert "-an" in command and command[-1].endswith("out.mp4")
    utils.stack_videos("top.mp4", "bottom.mp4", tmp_path / "out.mp4", params=params)
    assert len(calls) == 1


def test_hysteresis_export_entry_is_declared():
    entry = utils.scene_export(ROOT / "hysteresis" / "m01_hysteresis.py", "M01Hysteresis")
    assert entry.output == "m01_hysteresis.mp4"
    assert entry.delivery.pixels == (1440, 1080) and entry.delivery.fps == 30
    assert entry.delivery.delivery == "reencode"
    assert entry.preview.pixels == (960, 720) and entry.preview.fps == 15
    assert entry.preview_env == "M01_PREVIEW"
