#!/usr/bin/env python3
"""Verify exact flow semantics and text-free decoded facts of the final MP4."""
from __future__ import annotations

import argparse
import ast
import csv
import io
import json
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lie_bracket_four_step_motion as scene  # noqa: E402

TESSERACT = "/opt/homebrew/bin/tesseract"
PASS_COUNT = 0


def check(failures: list[str], name: str, ok: bool, detail: str = "") -> None:
    global PASS_COUNT
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    if ok:
        PASS_COUNT += 1
    else:
        failures.append(name)


def near(actual, expected) -> bool:
    return bool(np.allclose(actual, expected, atol=1e-10, rtol=0.0))


def ffprobe(path: Path) -> dict:
    output = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    return json.loads(output)


def decode_frame(video: Path, seconds: float) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", f"{seconds:.3f}", "-i", str(video),
         "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True,
    ).stdout
    expected = 1920 * 1080 * 3
    if len(raw) != expected:
        raise RuntimeError(f"short frame decode at {seconds:.3f}s: {len(raw)} bytes")
    return np.frombuffer(raw, dtype=np.uint8).reshape(1080, 1920, 3)


def decode_frame_index(video: Path, index: int) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"select=eq(n\\,{index})",
         "-fps_mode", "passthrough", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True,
    ).stdout
    if len(raw) != 1920 * 1080 * 3:
        raise RuntimeError(f"short frame decode at index {index}: {len(raw)} bytes")
    return np.frombuffer(raw, dtype=np.uint8).reshape(1080, 1920, 3)


def decode_image(path: Path) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-frames:v", "1",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True,
    ).stdout
    if len(raw) != 1920 * 1080 * 3:
        raise RuntimeError(f"short image decode {path}: {len(raw)} bytes")
    return np.frombuffer(raw, dtype=np.uint8).reshape(1080, 1920, 3)


def ocr_tokens(
    video: Path,
    seconds: float,
    page_mode: int,
    crop: tuple[int, int, int, int] | None = None,
) -> list[str]:
    command = ["ffmpeg", "-v", "error", "-ss", f"{seconds:.3f}", "-i", str(video)]
    if crop is not None:
        x, y, width, height = crop
        command.extend(["-vf", f"crop={width}:{height}:{x}:{y}"])
    command.extend(["-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"])
    png = subprocess.run(command, capture_output=True, check=True).stdout
    result = subprocess.run(
        [TESSERACT, "stdin", "stdout", "--psm", str(page_mode), "tsv"],
        input=png, capture_output=True, check=True,
    )
    tokens = []
    for row in csv.DictReader(io.StringIO(result.stdout.decode()), delimiter="\t"):
        text = row.get("text", "").strip()
        try:
            confidence = float(row.get("conf", "-1"))
        except ValueError:
            continue
        if confidence >= 20 and any(character.isalnum() for character in text):
            tokens.append(text)
    return tokens


def text_mobject_source_violations() -> list[str]:
    source = (HERE / "lie_bracket_four_step_motion.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    forbidden = {"Text", "Tex", "MathTex", "MarkupText", "Paragraph", "Title",
                 "StepWidget", "cjk_label", "build_model_time_label"}
    violations = []
    for node in ast.walk(tree):
        identifier = getattr(node, "id", None) or getattr(node, "name", None)
        if identifier in forbidden:
            violations.append(identifier)
        if isinstance(node, ast.Attribute) and node.attr in forbidden:
            violations.append(node.attr)
    return sorted(set(violations))


def top_level_boxes(path: Path) -> list[str]:
    boxes = []
    with path.open("rb") as handle:
        while header := handle.read(8):
            if len(header) < 8:
                break
            size, kind = struct.unpack(">I4s", header)
            if size < 8:
                break
            boxes.append(kind.decode("latin1"))
            handle.seek(size - 8, 1)
    return boxes


def magenta_pixels(frame: np.ndarray, region: tuple[slice, slice]) -> int:
    crop = frame[region]
    mask = (
        (crop[:, :, 0] > 140)
        & (crop[:, :, 2] > 120)
        & (crop[:, :, 1] < 0.7 * np.minimum(crop[:, :, 0], crop[:, :, 2]))
    )

    return int(np.count_nonzero(mask))

def nonwhite_pixels(frame: np.ndarray) -> int:
    return int(np.count_nonzero(np.min(frame, axis=2) < 245))


def model_to_pixel(point: tuple[float, float]) -> tuple[int, int]:
    world = scene.map_point(point, scene.MAIN_ORIGIN, scene.MAIN_SCALE)
    return (
        round((world[0] + scene.FRAME_WIDTH / 2) * scene.PX_PER_UNIT_X),
        round((scene.FRAME_HEIGHT / 2 - world[1]) * scene.PX_PER_UNIT_Y),
    )


def count_color_near(frame: np.ndarray, center: tuple[int, int], color: str, radius: int = 3) -> int:
    x, y = center
    crop = frame[max(0, y - radius):y + radius + 1, max(0, x - radius):x + radius + 1]
    if color == scene.BLUE:
        mask = (crop[:, :, 2] > 100) & (crop[:, :, 2] > 1.35 * crop[:, :, 0]) & (crop[:, :, 2] > crop[:, :, 1])
    else:
        mask = (crop[:, :, 0] > 150) & (crop[:, :, 1] > 60) & (crop[:, :, 0] > 1.3 * crop[:, :, 1]) & (crop[:, :, 1] > 1.2 * crop[:, :, 2])
    return int(np.count_nonzero(mask))


def count_gold_near(frame: np.ndarray, center: tuple[int, int], radius: int = 4) -> int:
    x, y = center
    crop = frame[max(0, y - radius):y + radius + 1, max(0, x - radius):x + radius + 1]
    return int(np.count_nonzero(
        (crop[:, :, 0] > 140) & (crop[:, :, 1] > 80) & (crop[:, :, 2] < 70)
    ))
def count_isolated_orange_tracer_pixels(
    frame: np.ndarray, *, comparison_panels: bool = False
) -> int:
    red, green, blue = (frame[:, :, index] for index in range(3))
    mask = (
        (red > 185)
        & (green > 70)
        & (blue < 90)
        & (blue < 0.55 * green)
        & (red > 1.3 * green)
    )

    def pixel_x(world_x: float) -> int:
        return round((world_x + scene.FRAME_WIDTH / 2) * scene.PX_PER_UNIT_X)

    def pixel_y(world_y: float) -> int:
        return round((scene.FRAME_HEIGHT / 2 - world_y) * scene.PX_PER_UNIT_Y)

    if comparison_panels:
        for panel_origin in (scene.PART_C_LEFT_ORIGIN, scene.PART_C_RIGHT_ORIGIN):
            y_top = pixel_y(panel_origin[1] + scene.PART_C_SCALE * 1.7)
            y_bottom = pixel_y(panel_origin[1] - scene.PART_C_SCALE * 0.1)
            y_start, y_end = sorted((y_top, y_bottom))
            for model_x in (0.0, 1.0):
                world_x = panel_origin[0] + scene.PART_C_SCALE * model_x
                x = pixel_x(world_x)
                mask[y_start:y_end, x - 20:x + 21] = False
    else:
        path_x, _ = model_to_pixel((1.0, 0.0))
        mask[:, path_x - 18:path_x + 19] = False

    return int(np.count_nonzero(mask))






def run() -> int:
    global PASS_COUNT
    PASS_COUNT = 0
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, default=HERE / "lie_bracket_four_step_motion.mp4")
    args = parser.parse_args()
    failures: list[str] = []
    source_text_violations = text_mobject_source_violations()
    check(failures, "scene source constructs no Text/MathTex or text helpers",
          not source_text_violations, repr(source_text_violations))
    video = args.video

    cases = (
        ("constant", [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], (0, 0)),
        ("affine", [(0, 0), (1, 0), (1, 1.6), (0, 1.6), (0, 0.6)], (0, 0.6)),
    )
    for case, endpoints, bracket in cases:
        actual = scene.flow_keyframes(case, 1.0)
        check(failures, f"{case} exact endpoints", all(near(a, b) for a, b in zip(actual, endpoints)), str(actual))
        midpoint = scene.flow_keyframes(case, 0.5)
        expected_midpoint = (
            [(0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5), (0, 0)]
            if case == "constant"
            else [(0, 0), (0.5, 0), (0.5, 0.65), (0, 0.65), (0, 0.15)]
        )
        check(failures, f"{case} exact model-time midpoint", all(near(a, b) for a, b in zip(midpoint, expected_midpoint)), str(midpoint))
        check(failures, f"{case} bracket at origin", near(scene.lie_bracket_at_origin(case), bracket))
        check(failures, f"{case} t-squared net displacement", near(scene.net_displacement(case, 0.5), np.asarray(bracket) * 0.25))
        starts = scene.flow_keyframes(case, 1.0)[:-1]
        derivative_matches_field = True
        for step, start in enumerate(starts):
            tau = 0.37
            point = scene.flow_segment(case, step, start, tau)
            expected_velocity = (
                scene.field_X(point) if step == 0
                else scene.field_Y(case, point) if step == 1
                else -scene.field_X(point) if step == 2
                else -scene.field_Y(case, point)
            )
            derivative_matches_field &= near(scene.flow_velocity(case, step, start, tau), expected_velocity)
        check(failures, f"{case} exact-flow derivative matches signed field", derivative_matches_field)

    check(failures, "50-second phase boundaries", scene.PART_BOUNDARIES == (0, 3, 15, 20, 23, 35, 40, 45, 50))
    check(failures, "each step is 2.6s motion plus 0.4s hold", scene.T_SLOT == 3.0 and scene.T_MOTION == 2.6 and scene.T_HOLD == 0.4)
    part_c_scale = getattr(scene, "PART_C_SCALE", 0.0)
    left_origin = getattr(scene, "PART_C_LEFT_ORIGIN", None)
    right_origin = getattr(scene, "PART_C_RIGHT_ORIGIN", None)
    check(failures, "Part C panels share the same scale",
          part_c_scale > 0 and left_origin is not None and right_origin is not None
          and left_origin[0] < right_origin[0])
    uniform_camera = (
        abs(scene.PX_PER_UNIT_X - scene.PX_PER_UNIT_Y) < 1e-9
        and near(scene.FRAME_WIDTH / scene.FRAME_HEIGHT, 16 / 9)
    )
    check(failures, "camera and spatial scale are uniform", uniform_camera)

    origin = (-0.8, -0.65)
    scale = 0.62
    field_x = scene.build_field_x(origin, scale)
    field_y_constant = scene.build_field_y("constant", origin, scale)
    field_y_affine = scene.build_field_y("affine", origin, scale)
    check(failures, "interleaved 2D field grids contain 25-30 arrows each",
          25 <= len(field_x) <= 30 and 25 <= len(field_y_affine) <= 30,
          f"X={len(field_x)}, Y={len(field_y_affine)}")
    x_field_directions = all(
        arrow.get_end()[0] > arrow.get_start()[0]
        and abs(arrow.get_end()[1] - arrow.get_start()[1]) < 1e-8
        for arrow in field_x
    )
    y_field_directions = all(
        arrow.get_end()[1] > arrow.get_start()[1]
        and abs(arrow.get_end()[0] - arrow.get_start()[0]) < 1e-8
        for arrow in field_y_affine
    )
    check(failures, "fixed background field arrows preserve positive directions",
          x_field_directions and y_field_directions)
    x_positions_fixed = len(field_x) == 30 and all(
        near(arrow.get_start(), scene.map_point(base, origin, scale))
        for arrow, base in zip(field_x, scene.FIELD_X_BASES)
    )
    y_positions_fixed = len(field_y_constant) == len(field_y_affine) and all(
        near(constant.get_start(), affine.get_start())
        for constant, affine in zip(field_y_constant, field_y_affine)
    )
    check(failures, "interleaved X/Y grid bases stay fixed during Y-field morph",
          x_positions_fixed and y_positions_fixed)
    field_arrow_scale = getattr(scene, "FIELD_ARROW_SCALE", 0.0)
    field_y_bases = getattr(scene, "FIELD_Y_BASES", ())
    y_lengths_linear = field_arrow_scale > 0 and len(field_y_bases) == len(field_y_affine) and all(
        near(np.linalg.norm(affine.get_end() - affine.get_start()),
             field_arrow_scale * scene.field_Y("affine", base)[1])
        for base, affine in zip(field_y_bases, field_y_affine)
    )
    affine_y_speeds = [scene.field_Y("affine", base)[1] for base in field_y_bases]
    check(failures, "2D Y samples straddle the x=0 unit-speed reference",
          any(speed < 1.0 for speed in affine_y_speeds)
          and any(near(speed, 1.0) for speed in affine_y_speeds)
          and any(speed > 1.0 for speed in affine_y_speeds),
          repr(list(zip(field_y_bases, affine_y_speeds))))
    check(failures, "2D Y vector lengths equal true field speed times common scale", y_lengths_linear)

    future_segments = scene.build_trajectory("constant", origin, scale, opacity=0.0)
    future_hidden = all(arrow.get_stroke_opacity() <= 1e-8 for arrow in future_segments)
    check(failures, "unstarted trajectory segments are invisible", future_hidden)

    tracer_position = getattr(scene, "tracer_position", None)
    check(failures, "signed analytic tracer-flow API exists", callable(tracer_position))
    if callable(tracer_position):
        tracer_cases = (
            ("constant", 0, (0.0, 0.0), 0.25, (0.25, 0.0)),
            ("constant", 2, (1.0, 0.0), 0.25, (0.75, 0.0)),
            ("affine", 1, (1.0, 0.0), 0.25, (1.0, 0.4)),
            ("affine", 3, (0.0, 1.6), 0.25, (0.0, 1.35)),
        )
        for case, step, start, elapsed, expected in tracer_cases:
            check(failures, f"tracer exact signed flow case {case}/{step}",
                  near(tracer_position(case, step, start, elapsed), expected))
    tracer_component = getattr(scene, "FlowTracers", None)
    if callable(tracer_component):
        tracer_pool = tracer_component(scene.MAIN_ORIGIN, scene.MAIN_SCALE)
        pool_sizes = (len(tracer_pool.global_tracers), len(tracer_pool.local_tracers))
        check(failures, "FlowTracers uses a small preallocated pool",
              8 <= pool_sizes[0] <= 12 and 3 <= pool_sizes[1] <= 5, repr(pool_sizes))
        tracer_pool.configure("affine", 1, (1.0, 0.0), scene.MAIN_ORIGIN, scene.MAIN_SCALE)
        tracer_pool.update_progress(0.18)
        tracer_active = any(line.get_stroke_opacity() > 0.05 for line in tracer_pool.all_tracers)
        tracer_pool.deactivate()
        tracer_off = all(line.get_stroke_opacity() <= 1e-8 for line in tracer_pool.all_tracers)
        check(failures, "tracer pool animates during flow and fully deactivates at holds",
              tracer_active and tracer_off)
    else:
        check(failures, "FlowTracers uses a small preallocated pool", False, "component missing")

    velocity_builder = getattr(scene, "build_local_velocity_arrow", None)
    check(failures, "point-attached local velocity-arrow API exists", callable(velocity_builder))
    if callable(velocity_builder):
        constant_points = scene.flow_keyframes("constant", scene.MODEL_STEP_TIME)
        constant_arrows = [
            velocity_builder("constant", step, constant_points[step], scene.MAIN_ORIGIN, scene.MAIN_SCALE)
            for step in range(4)
        ]
        constant_lengths = [
            np.linalg.norm(arrow.get_end() - arrow.get_start()) for arrow in constant_arrows
        ]
        constant_signs = all(
            np.dot(arrow.get_end() - arrow.get_start(),
                   np.append(scene.signed_field("constant", step, constant_points[step]), 0.0)) > 0.0
            for step, arrow in enumerate(constant_arrows)
        )
        check(failures, "constant-field local arrows are equal length and match all four flow signs",
              constant_signs and all(near(length, constant_lengths[0]) for length in constant_lengths))
        plus_y = velocity_builder("affine", 1, (1.0, 0.0), scene.MAIN_ORIGIN, scene.MAIN_SCALE)
        minus_y = velocity_builder("affine", 3, (0.0, 1.6), scene.MAIN_ORIGIN, scene.MAIN_SCALE)
        plus_length = np.linalg.norm(plus_y.get_end() - plus_y.get_start())
        minus_length = np.linalg.norm(minus_y.get_end() - minus_y.get_start())
        exact_tail = near(plus_y.get_start(), scene.map_point((1.0, 0.0), scene.MAIN_ORIGIN, scene.MAIN_SCALE)) and near(
            minus_y.get_start(), scene.map_point((0.0, 1.6), scene.MAIN_ORIGIN, scene.MAIN_SCALE)
        )
        signed_y = plus_y.get_end()[1] > plus_y.get_start()[1] and minus_y.get_end()[1] < minus_y.get_start()[1]
        check(failures, "local velocity arrow tail, sign, and 1.6x speed are exact",
              exact_tail and signed_y and near(plus_length / minus_length, 1.6))
        affine_points = scene.flow_keyframes("affine", scene.MODEL_STEP_TIME)
        affine_x_arrows = [
            velocity_builder("affine", step, affine_points[step], scene.MAIN_ORIGIN, scene.MAIN_SCALE)
            for step in (0, 2)
        ]
        affine_x_lengths = [
            np.linalg.norm(arrow.get_end() - arrow.get_start()) for arrow in affine_x_arrows
        ]
        check(failures, "affine +X and -X local control arrows are equal length",
              near(affine_x_lengths[0], affine_x_lengths[1]))
    else:
        check(failures, "local velocity arrow tail, sign, and 1.6x speed are exact", False, "builder missing")
    residual_builder = getattr(scene, "build_residual_arrow", None)
    residual = residual_builder(scene.MAIN_ORIGIN, scene.MAIN_SCALE) if callable(residual_builder) else None
    residual_exact = residual is not None and near(
        residual.get_start(), scene.map_point((0.0, 0.0), scene.MAIN_ORIGIN, scene.MAIN_SCALE)
    ) and near(
        residual.get_end(), scene.map_point((0.0, 0.6), scene.MAIN_ORIGIN, scene.MAIN_SCALE)
    )
    check(failures, "Part B residual arrow has exact zero-buffer endpoints", residual_exact)

    affine_panel = scene.build_panel_geometry("affine", scene.PART_C_RIGHT_ORIGIN, scene.PART_C_SCALE)
    moving_rig_type = getattr(scene, "MovingFlowRig", None)
    if callable(moving_rig_type):
        rig_tracers = scene.FlowTracers(scene.MAIN_ORIGIN, scene.MAIN_SCALE)
        rig = moving_rig_type(
            "affine", scene.MAIN_ORIGIN, scene.MAIN_SCALE,
            scene.build_field_x(scene.MAIN_ORIGIN, scene.MAIN_SCALE),
            field_y_affine, rig_tracers,
        )
        rig.configure_step("affine", 1, scene.ValueTracker(0.0))
        zero_progress_hidden = rig.path_segments[1].get_stroke_opacity() <= 1e-8
        check(failures, "zero-progress active trail stays invisible",
              zero_progress_hidden)
        tracker = scene.ValueTracker(0.37)
        rig.configure_step("affine", 1, tracker)
        expected_state = scene.model_position("affine", 1, 0.37)
        dot_and_arrow_aligned = near(
            rig.dot.get_center(), scene.map_point(expected_state, scene.MAIN_ORIGIN, scene.MAIN_SCALE)
        ) and near(rig.local_velocity_arrow.get_start(), rig.dot.get_center())
        dot_drawn_over_arrow = rig.dot.z_index > rig.local_velocity_arrow.z_index
        check(failures, "single progress update aligns active trail, velocity tail, and gold dot",
              dot_and_arrow_aligned and dot_drawn_over_arrow)
    else:
        check(failures, "single progress update aligns active trail, velocity tail, and gold dot", False,
              "moving rig missing")

    comparison_arrow = affine_panel[5]
    exact_residual = (
        near(comparison_arrow.get_start(), scene.map_point((0.0, 0.0), scene.PART_C_RIGHT_ORIGIN, scene.PART_C_SCALE))
        and near(comparison_arrow.get_end(), scene.map_point((0.0, 0.6), scene.PART_C_RIGHT_ORIGIN, scene.PART_C_SCALE))
    )
    check(failures, "comparison residual preserves exact origin and terminal endpoints", exact_residual)

    if not video.is_file():
        check(failures, "video exists", False, str(video))
    else:
        info = ffprobe(video)
        streams = info["streams"]
        stream = next((item for item in streams if item.get("codec_type") == "video"), {})
        check(failures, "H.264 1920x1080 yuv420p",
              (stream.get("codec_name"), stream.get("width"), stream.get("height"), stream.get("pix_fmt"))
              == ("h264", 1920, 1080, "yuv420p"))
        check(failures, "30 fps / 1500 frames", stream.get("r_frame_rate") == "30/1" and stream.get("nb_frames") == "1500")
        check(failures, "50s duration / no audio",
              abs(float(info["format"]["duration"]) - 50.0) < 0.02
              and all(item.get("codec_type") == "video" for item in streams), str(info["format"]["duration"]))
        boxes = top_level_boxes(video)
        check(failures, "MP4 faststart", "moov" in boxes and "mdat" in boxes and boxes.index("moov") < boxes.index("mdat"), str(boxes))
        decoded = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-f", "null", "-"], capture_output=True)
        check(failures, "full video decode", decoded.returncode == 0)

        if Path(TESSERACT).is_file():
            text_bands = {
                "upper heading band": (600, 0, 720, 180),
                "lower formula band": (600, 920, 720, 160),
            }
            ocr_results = {
                f"{name}/psm{mode}": ocr_tokens(video, 48.0, mode, crop)
                for name, crop in text_bands.items()
                for mode in (6, 11)
            }
            detections = {sample: tokens for sample, tokens in ocr_results.items() if tokens}
            check(failures, "full-resolution multi-mode OCR finds no displayed text",
                  not detections, repr(detections))
        else:
            check(failures, "Tesseract OCR is available", False, TESSERACT)

        first_frame = decode_frame(video, 0.0)
        part_a = decode_frame(video, 19.8)
        part_b = decode_frame(video, 39.8)
        part_c = decode_frame(video, 49.8)
        comparison_tracer_pixels = count_isolated_orange_tracer_pixels(
            part_c, comparison_panels=True
        )
        check(failures, "transient orange tracer marks are absent from the final comparison",
              comparison_tracer_pixels == 0, f"remaining pixels={comparison_tracer_pixels}")
        heading_ink = nonwhite_pixels(part_c[0:180, 600:1320])
        formula_band_ink = nonwhite_pixels(part_c[920:1080, 600:1320])
        check(failures, "comparison frame has no heading or formula glyph pixels",
              heading_ink < 10 and formula_band_ink < 10,
              f"upper band={heading_ink}, lower band={formula_band_ink}")
        check(failures, "first encoded frame already contains faint geometry", nonwhite_pixels(first_frame) > 1000)
        check(failures, "Part A contains closed path and state geometry", nonwhite_pixels(part_a) > 4000)
        part_b_residual = magenta_pixels(part_b, (slice(560, 735), slice(700, 800)))
        check(failures, "Part B terminal residual is present", part_b_residual > 20, f"magenta pixels={part_b_residual}")
        left_magenta = magenta_pixels(part_c, (slice(400, 740), slice(250, 850)))
        right_magenta = magenta_pixels(part_c, (slice(400, 740), slice(1000, 1600)))
        check(failures, "Part C left loop has no residual and right residual is visually legible",
              left_magenta < 5 and right_magenta >= 500,
              f"left={left_magenta}, right={right_magenta}")
        terminal_world = scene.map_point((0.0, 0.6), scene.PART_C_RIGHT_ORIGIN, scene.PART_C_SCALE)
        tip_x = round((terminal_world[0] + scene.FRAME_WIDTH / 2) * scene.PX_PER_UNIT_X)
        tip_y = round((scene.FRAME_HEIGHT / 2 - terminal_world[1]) * scene.PX_PER_UNIT_Y)
        tip_region = part_c[tip_y + 17:tip_y + 42, tip_x - 30:tip_x + 31]
        tip_mask = (
            (tip_region[:, :, 0] > 140)
            & (tip_region[:, :, 2] > 120)
            & (tip_region[:, :, 1] < 0.7 * np.minimum(tip_region[:, :, 0], tip_region[:, :, 2]))
        )
        tip_mask[:, 25:36] = False
        tip_wing_pixels = int(np.count_nonzero(tip_mask))
        terminal_pixel = part_c[tip_y, tip_x]
        gold_dot_visible = terminal_pixel[0] > 150 and terminal_pixel[1] > 90 and terminal_pixel[2] < 60
        check(failures, "comparison arrowhead wings show beyond the gold terminal dot",
              tip_wing_pixels > 20 and gold_dot_visible,
              f"wing magenta={tip_wing_pixels}, terminal RGB={terminal_pixel.tolist()}")
        first_hold = decode_frame(video, 45.1)
        last_hold = decode_frame(video, 49.8)
        pixel_difference = np.abs(first_hold.astype(np.int16) - last_hold.astype(np.int16))
        differing_pixels = int(np.count_nonzero(np.max(pixel_difference, axis=2) > 8))
        hold_mean_delta = float(np.mean(pixel_difference))
        check(failures, "Part C remains static for the final five seconds",
              hold_mean_delta < 0.01 and differing_pixels < 100,
              f"mean pixel delta={hold_mean_delta:.6f}, pixels>8={differing_pixels}")
        if hasattr(scene, "MovingFlowRig"):
            probes = (
                (4.3, "constant", 0, 3.0),
                (5.0, "constant", 0, 3.0),
                (27.0, "affine", 1, 26.0),
                (28.0, "affine", 1, 26.0),
                (33.0, "affine", 3, 32.0),
                (34.0, "affine", 3, 32.0),
            )
            probe_results = []
            for time, case, step, slot_start in probes:
                frame = decode_frame(video, time)
                progress = min(1.0, max(0.0, (time - slot_start) / scene.T_MOTION))
                step_start = scene.flow_keyframes(case, scene.MODEL_STEP_TIME)[step]
                state = scene.model_position(case, step, progress)
                center = model_to_pixel(state)
                velocity = scene.flow_velocity(case, step, step_start, progress)
                pixel_direction = np.array([velocity[0], -velocity[1]], dtype=float)
                pixel_direction /= np.linalg.norm(pixel_direction)
                behind = tuple(np.round(np.asarray(center) - 18 * pixel_direction).astype(int))
                ahead = tuple(np.round(np.asarray(center) + 18 * pixel_direction).astype(int))
                color = scene.BLUE if step in (0, 2) else scene.ORANGE
                probe_results.append(
                    count_gold_near(frame, center) > 5
                    and count_color_near(frame, behind, color) > 0
                    and count_color_near(frame, ahead, color) > 0
                )
            check(failures, "decoded mid-motion frames align gold dot, trail endpoint, and local-arrow tail",
                  all(probe_results), repr(list(zip((probe[0] for probe in probes), probe_results))))
            future_frame_a = decode_frame(video, 4.3)
            future_frame_b = decode_frame(video, 27.5)
            future_a = count_color_near(future_frame_a, model_to_pixel((1.0, 0.5)), scene.ORANGE, 5)
            future_b = count_color_near(future_frame_b, model_to_pixel((0.5, 1.6)), scene.BLUE, 5)
            check(failures, "rendered future path segments remain invisible",
                  future_a == 0 and future_b == 0, f"orange A={future_a}, blue B={future_b}")
            tracer_motion_counts = {
                time: count_isolated_orange_tracer_pixels(decode_frame(video, time))
                for time in (7.5, 28.5)
            }
            check(failures, "distinct short orange tracers are visible in both motion examples",
                  all(count >= 250 for count in tracer_motion_counts.values()),
                  repr(tracer_motion_counts))
            tracer_hold_counts = {
                time: count_isolated_orange_tracer_pixels(decode_frame(video, time))
                for time in (5.8, 28.8)
            }
            check(failures, "orange tracer marks are absent during the 0.4s holds",
                  all(count == 0 for count in tracer_hold_counts.values()),
                  repr(tracer_hold_counts))
        else:
            check(failures, "decoded mid-motion frames align gold dot, trail endpoint, and local-arrow tail",
                  False, "moving rig absent")
            check(failures, "rendered future path segments remain invisible", False, "moving rig absent")

    keyframe_indices = {
        "part_a_closed.png": 599,
        "part_b_nonclosed.png": 1199,
        "part_c_comparison.png": 1499,
        "stage_02s.png": 60,
        "stage_07s.png": 210,
        "stage_13s.png": 390,
        "stage_18s.png": 540,
        "stage_22s.png": 660,
        "stage_28s.png": 840,
        "stage_34s.png": 1020,
        "stage_38s.png": 1140,
        "stage_48s.png": 1440,
        "lie_bracket_four_step_motion_final.png": 1499,
    }
    for filename, index in keyframe_indices.items():
        image = HERE / filename if filename == "lie_bracket_four_step_motion_final.png" else HERE / "keyframes" / filename
        valid = False
        if image.is_file():
            image_info = ffprobe(image)
            image_stream = image_info["streams"][0]
            valid = (image_stream.get("width"), image_stream.get("height")) == (1920, 1080)
            if valid and video.is_file():
                valid = np.array_equal(decode_image(image), decode_frame_index(video, index))
        check(failures, f"MP4-derived 1920x1080 image {filename}", valid)

    contact_sheet = HERE / "keyframes" / "contact_sheet_3x3.png"
    contact_ok = False
    if contact_sheet.is_file():
        contact_info = ffprobe(contact_sheet)["streams"][0]
        contact_ok = (contact_info.get("width"), contact_info.get("height")) == (1920, 1080)
    check(failures, "unlabelled nine-frame contact sheet is 1920x1080", contact_ok)

    print(f"{'VERIFICATION PASSED' if not failures else 'VERIFICATION FAILED'}: {PASS_COUNT} PASS, {len(failures)} FAIL")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(run())
