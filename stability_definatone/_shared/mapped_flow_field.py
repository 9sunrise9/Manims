"""Streamlines of a source-plane field carried by a time-varying coordinate map.

Streamline geometry is integrated once in source coordinates. At each scene
update its points are mapped by F_s, while arc-time and band travel are
recomputed from the instantaneous pushforward DF_s f. This deliberately models
the instantaneous field and omits map-velocity terms.
"""
from __future__ import annotations

import numpy as np
from manim import VMobject, VGroup

from stability_flow_field import streamlines, seed_bases

BASE_WIDTH = 1.5
BASE_OPACITY = 0.16
BAND_WIDTH = 1.7
BAND_OPACITY = 0.32
BAND_PERIOD = 1.0
END_FADE = 0.55
GOLDEN = 0.6180339887498949


def mapped_streamline_group(axes, rhs, pushforward, map_state, warp, clock,
                           *, source_half=(3.1, 11.81), cell=(1.45, 1.55),
                           clip=(3.1, 2.2), color="#8C99A6", line_key=None,
                           key_spacing=None, excluded_keys=(), exclusion_radius=0.,
                           line_filter=None, opacity_scale=1.0):
    """Build real streamlines with mapped geometry and instantaneous travel bands.

    ``rhs`` and ``pushforward`` operate in source data coordinates. Base paths
    are RK4 streamlines of rhs; mapping preserves them as integral curves of
    the instantaneous pushed field at fixed s. ``clock`` is model time.
    Optional ``line_key`` deduplicates invariant families; ``excluded_keys``
    removes selected families and their ``exclusion_radius`` neighborhoods.
    """
    if line_key is not None and (key_spacing is None or key_spacing <= 0):
        raise ValueError("key_spacing must be positive when line_key is provided")
    half_x, half_y = map(float, source_half)
    seeds = seed_bases(
        source_half, cell,
        lambda p: abs(float(p[0])) < half_x and abs(float(p[1])) < half_y,
        mirror=True,
    )
    def source_rhs(p):
        value = np.asarray(rhs(np.asarray(p, dtype=float)[:2]), dtype=float)
        return np.array([value[0], value[1], 0.0])

    lines = streamlines(
        source_rhs, seeds,
        lambda p: abs(float(p[0])) < half_x and abs(float(p[1])) < half_y,
        period=BAND_PERIOD,
    )
    if line_key is not None:
        selected = []
        seen = set()
        excluded = tuple(float(value) for value in excluded_keys)
        for line in lines:
            key = float(line_key(np.asarray(line.seed, dtype=float)[:2]))
            if any(abs(key - value) <= exclusion_radius for value in excluded):
                continue
            bucket = int(np.floor(key / key_spacing))
            if bucket not in seen:
                selected.append(line)
                seen.add(bucket)
        lines = selected
    if line_filter is not None:
        lines = [line for line in lines if line_filter(line)]
    group = VGroup()
    records = []
    for line_index, line in enumerate(lines):
        pieces = []
        for _ in range(len(line.points) - 1):
            piece = VMobject(color=color, stroke_width=BASE_WIDTH, fill_opacity=0.)
            group.add(piece)
            pieces.append(piece)
        records.append((line_index, line, pieces))

    def update(_group):
        s = float(warp.get_value())
        t = float(clock.get_value())
        travel_times = []
        for line_index, source, pieces in records:
            states = source.points[:, :2]
            mapped = np.asarray([map_state(p, s) for p in states])
            dpoints = np.diff(mapped, axis=0)
            lengths = np.linalg.norm(dpoints, axis=1)
            arc = np.concatenate(([0.], np.cumsum(lengths)))
            speeds = np.asarray([
                np.linalg.norm(np.asarray(pushforward(p, s, rhs(p)), dtype=float))
                for p in states
            ])
            inverse = 1. / np.maximum(speeds, 1.e-12)
            tau = np.concatenate(([0.], np.cumsum(
                .5 * lengths * (inverse[:-1] + inverse[1:]))))
            travel_times.append(tau)
            phase = BAND_PERIOD * ((line_index * GOLDEN) % 1.)
            mids = .5 * (arc[:-1] + arc[1:])
            tau_mid = .5 * (tau[:-1] + tau[1:])
            crest = .5 * (1. + np.cos(2. * np.pi * (tau_mid - t - phase) / BAND_PERIOD))
            opacity_env = np.clip(np.minimum(mids, arc[-1] - mids) / END_FADE, 0., 1.)
            opacity_env = opacity_env * opacity_env * (3. - 2. * opacity_env)
            visible = [
                abs(p[0]) <= clip[0] and abs(p[1]) <= clip[1]
                for p in mapped
            ]
            for k, piece in enumerate(pieces):
                p0, p1 = mapped[k], mapped[k + 1]
                piece.set_points_as_corners([axes.c2p(*p0), axes.c2p(*p1)])
                keep = visible[k] and visible[k + 1]
                if not keep:
                    piece.set_stroke(opacity=0.)
                    continue
                band = float(crest[k] * opacity_env[k])
                piece.set_stroke(
                    width=BASE_WIDTH + BAND_WIDTH * band,
                    opacity=opacity_scale * opacity_env
                    * (BASE_OPACITY + BAND_OPACITY * band),
                )
        _group.travel_times = tuple(travel_times)
        return _group

    group.set_z_index(-1)
    group.add_updater(update)
    update(group)
    group.source_lines = tuple(record[1] for record in records)
    group.line_records = tuple(records)
    group.streamline_count = len(records)
    return group
