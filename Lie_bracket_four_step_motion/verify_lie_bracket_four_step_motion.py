#!/usr/bin/env python3
"""Verify exact flow mathematics and rendered-media facts for the final MP4."""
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
ORANGE_COLOR = scene.ManimColor(scene.ORANGE)
MAGENTA_COLOR = scene.ManimColor(scene.MAGENTA)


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


def count_color_near(
    frame: np.ndarray, center: tuple[int, int], color: str, radius: int = 4
) -> int:
    x, y = center
    crop = frame[max(0, y - radius):y + radius + 1, max(0, x - radius):x + radius + 1]
    if color == scene.BLUE:
        mask = (crop[:, :, 2] > 100) & (crop[:, :, 2] > 1.35 * crop[:, :, 0]) & (crop[:, :, 2] > crop[:, :, 1])
    elif color == scene.MAGENTA:
        mask = (
            (crop[:, :, 0] > 140)
            & (crop[:, :, 2] > 120)
            & (crop[:, :, 1] < 0.7 * np.minimum(crop[:, :, 0], crop[:, :, 2]))
        )
    elif color == scene.AXIS_GREY:
        mask = (
            (crop[:, :, 0] > 65) & (crop[:, :, 0] < 150)
            & (np.abs(crop[:, :, 0].astype(np.int16) - crop[:, :, 1].astype(np.int16)) < 35)
            & (crop[:, :, 2] > crop[:, :, 0])
        )
    else:
        mask = (crop[:, :, 0] > 150) & (crop[:, :, 1] > 60) & (crop[:, :, 0] > 1.3 * crop[:, :, 1]) & (crop[:, :, 1] > 1.2 * crop[:, :, 2])
    return int(np.count_nonzero(mask))


def pixel_patch(frame: np.ndarray, center: tuple[int, int], radius: int = 12) -> np.ndarray:
    x, y = center
    return frame[y - radius:y + radius + 1, x - radius:x + radius + 1].astype(np.int16)



def count_gold_near(frame: np.ndarray, center: tuple[int, int], radius: int = 4) -> int:
    x, y = center
    crop = frame[max(0, y - radius):y + radius + 1, max(0, x - radius):x + radius + 1]
    return int(np.count_nonzero(
        (crop[:, :, 0] > 140) & (crop[:, :, 1] > 80) & (crop[:, :, 2] < 70)
    ))






def verify_affine_rig(failures: list[str]) -> None:
    origin = scene.MAIN_ORIGIN
    scale = scene.MAIN_SCALE
    probe = scene.build_local_y_probe("affine", (0.0, 0.0), origin, scale)
    rig = scene.MovingFlowRig("affine", origin, scale, probe)
    progress = 0.63
    for step in range(4):
        canonical = np.asarray(scene.flow_keyframes("affine", scene.MODEL_STEP_TIME)[step])
        custom_start = canonical + np.array([0.17, -0.11])
        tracker = scene.ValueTracker(progress)
        rig.configure_step("affine", step, tracker, custom_start)
        expected = scene.flow_segment("affine", step, custom_start,
                                      scene.MODEL_STEP_TIME * progress)
        expected_world = scene.map_point(expected, origin, scale)
        path_end = rig.path_segments[step].get_end()
        probe_start = probe.get_start()
        probe_end = probe.get_end()
        reference_start = expected_world
        reference_end = reference_start + scale * scene.LOCAL_VELOCITY_ARROW_SCALE * np.array([
            *scene.field_Y("affine", (0.0, 0.0)), 0.0])
        tangent_vector = rig.local_velocity_arrow.get_end() - rig.local_velocity_arrow.get_start()
        difference_start = rig.probe_difference.get_start()
        difference_end = rig.probe_difference.get_end()
        reference_ok = (
            near(rig.translated_probe.get_start(), reference_start)
            and near(rig.translated_probe.get_end(), reference_end)
            and near(difference_start, reference_end)
            and near(difference_end, probe_end)
        ) if step in (0, 1) else True
        geometry_ok = (
            near(rig.dot.get_center(), expected_world)
            and near(path_end, expected_world)
            and near(probe_start, expected_world)
            and near(probe_end - probe_start,
                     np.array([*(scene.field_Y("affine", expected)
                                 * scale * scene.LOCAL_VELOCITY_ARROW_SCALE), 0.0]))
            and np.isfinite(tangent_vector).all()
            and np.linalg.norm(tangent_vector) > 0
            and reference_ok
        )
        check(failures, f"affine rig custom-start geometry step {step}", geometry_ok,
              f"dot={rig.dot.get_center()}, expected={expected_world}, "
              f"path={path_end}, probe={probe_start}->{probe_end}, "
              f"ref={rig.translated_probe.get_start()}->{rig.translated_probe.get_end()}, "
              f"expected_ref={reference_start}->{reference_end}, "
              f"diff={difference_start}->{difference_end}")
        rig.finish_step()


def run() -> int:
    global PASS_COUNT
    PASS_COUNT = 0
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, default=HERE / "lie_bracket_four_step_motion.mp4")
    parser.add_argument("--math-only", action="store_true",
                        help="run mathematical and runtime-geometry checks without media")
    args = parser.parse_args()
    failures: list[str] = []
    verify_affine_rig(failures)
    cases = ("constant", "affine")
    for case in cases:
        for step_time in (0.75, 0.4):
            actual = scene.flow_keyframes(case, step_time)
            expected = ((0, 0), (step_time, 0),
                        (2 * step_time, (1 + step_time) * step_time + step_time**2 / 2)
                        if case == "affine" else (step_time, step_time),
                        ((step_time, actual[2][1]) if case == "affine" else (0, step_time)),
                        (0, step_time**2 if case == "affine" else 0))
            check(failures, f"{case} exact endpoints at t={step_time}",
                  all(near(a, b) for a, b in zip(actual, expected)), str(actual))
            check(failures, f"{case} net displacement at t={step_time}",
                  near(scene.net_displacement(case, step_time), expected[-1]))
            derivative_ok = True
            for step, start in enumerate(actual[:-1]):
                tau, epsilon = 0.37 * step_time, 1e-6
                plus = scene.flow_segment(case, step, start, tau + epsilon)
                minus = scene.flow_segment(case, step, start, tau - epsilon)
                derivative_ok &= near((plus - minus) / (2 * epsilon),
                                      scene.flow_velocity(case, step, start, tau))
            check(failures, f"{case} exact flow derivative equals signed field at t={step_time}", derivative_ok)
    check(failures, "affine positive and negative exact Y maps include x component",
          near(scene.flow_segment("affine", 1, (0.3, -0.2), 0.4),
               (0.7, -0.2 + 1.3 * 0.4 + 0.08))
          and near(scene.flow_segment("affine", 3, (0.7, 0.4), 0.4),
                   (0.3, 0.4 - 1.7 * 0.4 + 0.08)))
    check(failures, "constant Part A uses unit-time closed square",
          scene.case_step_time("constant") == 1.0
          and scene.flow_keyframes("constant", scene.case_step_time("constant")) ==
          ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0), (0.0, 0.0)))
    check(failures, "affine model retains three-quarter step time",
          scene.case_step_time("affine") == 0.75)
    field_change_ok = True
    for s in (0.0, 0.2, 0.75):
        p_s = scene.flow_segment("affine", 0, (0.0, 0.0), s)
        field_change = scene.field_Y("affine", p_s) - scene.field_Y("affine", (0.0, 0.0))
        field_change_ok &= near(field_change, (0.0, s))
        field_change_ok &= near(field_change, s * scene.lie_bracket_at_origin("affine"))
    check(failures, "affine field difference equals s times bracket", field_change_ok)
    t = 0.75
    xy = scene.flow_keyframes("affine", t)[2]
    yx = scene.flow_segment(
        "affine", 0,
        scene.flow_segment("affine", 1, (0.0, 0.0), t),
        t,
    )
    check(failures, "affine XY composition at t=0.75",
          near(xy, (1.5, 1.59375)), str(xy))
    check(failures, "affine YX composition at t=0.75",
          near(yx, (1.5, 1.03125)), str(yx))
    check(failures, "affine XY minus YX is (0,t^2)",
          near(np.asarray(xy) - yx, (0.0, t * t)))
    half = t / 2
    half_closed = scene.flow_keyframes("affine", half)[-1]
    check(failures, "four-step half-time closed flow is quarter displacement",
          near(half_closed, (0.0, t * t / 4))
          and near(half_closed, np.asarray(scene.net_displacement("affine", t)) / 4),
          str(half_closed))
    check(failures, "bracket field is spatially constant",
          all(near(scene.bracket_field(point), (0.0, 1.0))
              for point in ((0.0, 0.0), (1.5, -2.0), (-3.25, 4.5))))
    normalized = np.asarray(scene.net_displacement("affine", t)) / (t * t)
    check(failures, "normalized four-step displacement equals bracket field",
          near(normalized, scene.bracket_field((0.37, -1.2))))
    check(failures, "first-scene boundary remains 14 seconds",
          scene.PART_BOUNDARIES[1] == 14)
    check(failures, "affine output duration is 50 to 60 seconds",
          50 <= scene.T_TOTAL <= 60)
    check(failures, "final hold is exactly four seconds",
          scene.PART_BOUNDARIES[-1] - scene.PART_BOUNDARIES[-2] == 4)
    check(failures, "declared phase boundaries span declared output duration",
          scene.PART_BOUNDARIES[0] == 0
          and scene.PART_BOUNDARIES[-1] == scene.T_TOTAL)
    check(failures, "declared scene phase durations match approved beats",
          tuple(b - a for a, b in zip(scene.PART_BOUNDARIES, scene.PART_BOUNDARIES[1:]))
          == (14, 4, 6, 8, 8, 9, 4))
    # Contract: build_labeled_axes returns Group(x_axis, y_axis, labels...).
    axis_builder = getattr(scene, "build_labeled_axes", None)
    check(failures, "labeled axes builder is available", callable(axis_builder))
    if callable(axis_builder):
        labeled_axes = axis_builder(scene.MAIN_ORIGIN, scene.MAIN_SCALE)
        x_axis, y_axis = labeled_axes[0], labeled_axes[1]
        label_bounds_ok = all(
            (mob.get_left()[0] - scene.MAIN_ORIGIN[0]) / scene.MAIN_SCALE
            >= scene.AXIS_X_RANGE[0]
            and (mob.get_right()[0] - scene.MAIN_ORIGIN[0]) / scene.MAIN_SCALE
            <= scene.AXIS_X_RANGE[1]
            and (mob.get_bottom()[1] - scene.MAIN_ORIGIN[1]) / scene.MAIN_SCALE
            >= scene.AXIS_Y_MIN
            and (mob.get_top()[1] - scene.MAIN_ORIGIN[1]) / scene.MAIN_SCALE
            <= scene.AXIS_Y_RANGE[1]
            for mob in labeled_axes[2:]
        )
        check(failures, "labeled axes return positive x/y arrows and in-range labels",
              x_axis.get_end()[0] > x_axis.get_start()[0]
              and abs(x_axis.get_end()[1] - x_axis.get_start()[1]) < 1e-8
              and y_axis.get_end()[1] > y_axis.get_start()[1]
              and abs(y_axis.get_end()[0] - y_axis.get_start()[0]) < 1e-8
              and label_bounds_ok)
    check(failures, "spatial camera scale is uniform",
          abs(scene.PX_PER_UNIT_X - scene.PX_PER_UNIT_Y) < 1e-9
          and near(scene.FRAME_WIDTH / scene.FRAME_HEIGHT, 16 / 9))
    check(failures, "affine Y field includes its x component",
          near(scene.field_Y("affine", (-0.5, 0.2)), (1, 0.5))
          and near(scene.field_Y("affine", (1.5, 0.2)), (1, 2.5))
          and near(scene.field_Y("constant", (1.5, 0.2)), (0, 1)))
    check(failures, "bracket remains unit vertical unlike finite displacement",
          near(scene.lie_bracket_at_origin("affine"), (0, 1))
          and near(scene.bracket_field((0, 0)), (0, 1))
          and not near(scene.net_displacement("affine", 0.75), (0, 1)))
    bases = scene.BRACKET_FIELD_BASES
    arrows = scene.build_bracket_field(scene.MAIN_ORIGIN, scene.MAIN_SCALE)
    check(failures, "sparse bracket arrows encode constant (0,1)",
          bool(bases) and len(arrows) == len(bases)
          and all(near(scene.bracket_field(point), (0, 1)) for point in bases)
          and all(arrow.get_end()[1] > arrow.get_start()[1]
                  and abs(arrow.get_end()[0] - arrow.get_start()[0]) < 1e-8
                  for arrow in arrows))
    probes = [scene.build_local_y_probe("affine", (x, 0), scene.MAIN_ORIGIN, scene.MAIN_SCALE)
              for x in (-0.5, 1.5)]
    vectors = [arrow.get_end() - arrow.get_start() for arrow in probes]
    check(failures, "orange probe follows full positive Y vector",
          all(v[0] > 0 and v[1] > 0 for v in vectors)
          and vectors[1][0] > 0 and vectors[1][1] > vectors[0][1])
    tangent = scene.flow_velocity("affine", 1, (0.3, 0.2), 0.25)
    check(failures, "positive Y tangent carries x and y components",
          near(tangent, (1, 1.55)))
    def model_bounds(mob):
        return (
            (mob.get_left()[0] - scene.MAIN_ORIGIN[0]) / scene.MAIN_SCALE,
            (mob.get_right()[0] - scene.MAIN_ORIGIN[0]) / scene.MAIN_SCALE,
            (mob.get_bottom()[1] - scene.MAIN_ORIGIN[1]) / scene.MAIN_SCALE,
            (mob.get_top()[1] - scene.MAIN_ORIGIN[1]) / scene.MAIN_SCALE,
        )

    local_builder = getattr(scene, "build_local_annotation", None)
    check(failures, "local annotation anchor builder is available", callable(local_builder))
    if callable(local_builder):
        annotation = local_builder(r"p_2=(1.5,1.59375)", (1.5, 1.59375),
                                   (0.1, 0.1), scene.BLUE)
        check(failures, "local annotation is MathTex at model anchor plus offset",
              isinstance(annotation, scene.MathTex)
              and abs((annotation.get_center()[0] - scene.MAIN_ORIGIN[0])
                      / scene.MAIN_SCALE - 1.6) < 0.05
              and abs((annotation.get_center()[1] - scene.MAIN_ORIGIN[1])
                      / scene.MAIN_SCALE - 1.69375) < 0.05)
    source = (HERE / "lie_bracket_four_step_motion.py").read_text(encoding="utf-8")
    required_local_relations = (
        r"\varphi_s^X", r"\varphi_s^Y", r"\varphi_{-s}^X", r"\varphi_{-s}^Y",
        r"\Delta Y=(0,s)", r"\Delta Y=t[X,Y]",
        r"\Delta p_{XY-YX}", r"\Delta p(t/2)=\tfrac14\Delta p(t)",
        r"[X,Y](p_0)=\lim_{t\to0}", r"[X,Y]=(0,1)",
        r"q_1=(0.75,1.03125)", r"p_{YX}=(1.5,1.03125)",
    )
    check(failures, "localized motion, comparison, and bracket formulas are present",
          all(expression in source for expression in required_local_relations))
    check(failures, "affine step timing retains 2.5s slots with 1.5s motion and 1s result",
          scene.T_SLOT == 2.5 and scene.AFFINE_MOTION_TIME == 1.5
          and scene.ENDPOINT_RESULT_DWELL == 1.0
          and "run_time=AFFINE_MOTION_TIME" in source
          and "self.wait(ENDPOINT_RESULT_DWELL)" in source)
    check(failures, "main affine endpoint results are shown after flow completion",
          all(value in source for value in
              ("p_1=(0.75,0)", "p_2=(1.5,1.59375)",
               "p_3=(0.75,1.59375)", "p_4=(0,0.5625)"))
          and source.index("self.rig.finish_step()") < source.index("result = build_local_annotation"))
    check(failures, "final bracket result is concise",
          r"[X,Y]=(0,1)" in source)
    check(failures, "Part A motion timing remains unchanged",
          scene.T_MOTION == 2.1 and "self.run_steps(\"constant\", 2.0)" in source)
    half_label_builder = getattr(scene, "build_half_time_progress_label", None)
    check(failures, "half-time progress label builder is available",
          callable(half_label_builder))
    if callable(half_label_builder):
        half_dot = scene.Dot(
            scene.map_point((0.0, 0.0), scene.MAIN_ORIGIN, scene.MAIN_SCALE),
            radius=scene.DOT_RADIUS * 0.8,
            color=scene.GOLD,
        )
        half_progress_label = half_label_builder(half_dot)
        check(failures, "half-time progress label builder returns MathTex",
              isinstance(half_progress_label, scene.MathTex))
        if isinstance(half_progress_label, scene.MathTex):
            half_vertices = (
                (0.0, 0.0),
                (0.375, 0.0),
                (0.75, 0.64),
                (0.375, 0.64),
                (0.0, 0.140625),
            )

            def label_is_next_to_dot() -> bool:
                dx = abs(half_progress_label.get_center()[0] - half_dot.get_center()[0])
                dy = abs(half_progress_label.get_center()[1] - half_dot.get_center()[1])
                return dx <= 0.5 * scene.MAIN_SCALE and dy <= 0.5 * scene.MAIN_SCALE

            initially_next_to_dot = label_is_next_to_dot()
            check(failures, "half-time progress label is next to its Dot",
                  initially_next_to_dot)
            stays_inside = True
            stays_next_to_dot = True
            for vertex in half_vertices:
                half_dot.move_to(
                    scene.map_point(vertex, scene.MAIN_ORIGIN, scene.MAIN_SCALE))
                half_progress_label.update(0)
                bounds = model_bounds(half_progress_label)
                stays_inside = stays_inside and (
                    bounds[0] >= scene.AXIS_X_RANGE[0]
                    and bounds[1] <= scene.AXIS_X_RANGE[1]
                    and bounds[2] >= scene.AXIS_Y_MIN
                    and bounds[3] <= scene.AXIS_Y_RANGE[1]
                )
                stays_next_to_dot = stays_next_to_dot and label_is_next_to_dot()
            check(failures, "half-time progress label follows Dot inside coordinate ranges",
                  stays_inside)
            check(failures, "half-time progress label remains next to moving Dot",
                  stays_next_to_dot)

    if args.math_only:
        print(f"{'VERIFICATION PASSED' if not failures else 'VERIFICATION FAILED'}: "
              f"{PASS_COUNT} PASS, {len(failures)} FAIL")
        return 1 if failures else 0

    video = args.video

    if not video.is_file():
        check(failures, "video exists", False, str(video))
    else:
        info = ffprobe(video)
        streams = info["streams"]
        stream = next((item for item in streams if item.get("codec_type") == "video"), {})
        check(failures, "H.264 1920x1080 yuv420p",
              (stream.get("codec_name"), stream.get("width"), stream.get("height"), stream.get("pix_fmt")) == ("h264", 1920, 1080, "yuv420p"))
        check(failures, "30 fps / 1590 frames", stream.get("r_frame_rate") == "30/1" and stream.get("nb_frames") == "1590")
        check(failures, "53s duration / no audio",
              abs(float(info["format"]["duration"]) - 53.0) < 0.02
              and all(item.get("codec_type") == "video" for item in streams),
              str(info["format"]["duration"]))
        boxes = top_level_boxes(video)
        check(failures, "MP4 faststart", "moov" in boxes and "mdat" in boxes and boxes.index("moov") < boxes.index("mdat"), str(boxes))
        decoded = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-f", "null", "-"], capture_output=True)
        check(failures, "full video decode", decoded.returncode == 0)

        part_a = decode_frame(video, 13.5)
        check(failures, "Part A remains constant-field without purple displacement",
              magenta_pixels(part_a, (slice(None), slice(None))) == 0
              and nonwhite_pixels(part_a) > 1000)
        first = decode_frame(video, 0)
        final = decode_frame(video, 52.9)
        check(failures, "first and final frames contain geometry",
              nonwhite_pixels(first) > 1000 and nonwhite_pixels(final) > 1000)
        first_hold = decode_frame(video, 49.1).astype(np.float32)
        final_hold = decode_frame(video, 52.9).astype(np.float32)
        mse = float(np.mean((first_hold - final_hold) ** 2))
        psnr = float("inf") if mse == 0.0 else 20.0 * np.log10(255.0 / np.sqrt(mse))
        check(failures, "final composition freezes through four-second hold",
              psnr > 55.0, f"PSNR={psnr:.2f} dB")

        cover = HERE / "lie_bracket_four_step_motion_final.png"
        cover_ok = cover.is_file()
        if cover_ok:
            cover_info = ffprobe(cover)["streams"][0]
            cover_ok = (cover_info.get("width"), cover_info.get("height")) == (1920, 1080)
            if cover_ok:
                cover_ok = np.array_equal(decode_image(cover), decode_frame_index(video, 1589))
        check(failures, "cover PNG matches final MP4 frame", cover_ok)

    print(f"{'VERIFICATION PASSED' if not failures else 'VERIFICATION FAILED'}: {PASS_COUNT} PASS, {len(failures)} FAIL")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(run())
