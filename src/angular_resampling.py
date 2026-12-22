"""Resample vibration from equal time steps to equal shaft angles.

When speed changes, a bearing fault spreads over many frequencies but stays at one order,
which is a fixed number of events per shaft turn. Sampling by angle brings it back to one line.
"""

from __future__ import annotations

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.signal import butter, sosfiltfilt


def pulse_times(tacho: np.ndarray, fs: float, level: float) -> np.ndarray:
    """Times (s) where a tachometer signal rises through ``level``, interpolated."""
    y = np.asarray(tacho, dtype=float) - level
    i = np.flatnonzero((y[:-1] < 0) & (y[1:] >= 0))
    return (i - y[i] / (y[i + 1] - y[i])) / fs


def shaft_angle(pulses: np.ndarray, pulses_per_turn: int = 1) -> CubicSpline:
    """Smooth function giving shaft angle in turns at any time between the pulses."""
    p = np.asarray(pulses, dtype=float)
    if p.size < 4:
        raise ValueError("at least four tachometer pulses are needed")
    if np.any(np.diff(p) <= 0):
        raise ValueError("pulse times must increase")
    if pulses_per_turn < 1:
        raise ValueError("pulses_per_turn must be at least 1")
    return CubicSpline(p, np.arange(p.size) / pulses_per_turn)


def resample_to_angle(
    signal: np.ndarray, fs: float, angle: CubicSpline, samples_per_turn: int
) -> tuple[np.ndarray, np.ndarray]:
    """Return angle (turns) and signal at equal angle steps between first and last pulse.

    A low-pass filter set for the slowest speed is applied first when it is needed, so
    content above half the angular sampling rate cannot fold back as a false order.
    """
    x = np.asarray(signal, dtype=float)
    t = np.arange(x.size) / fs
    start, stop = angle.x[0], min(angle.x[-1], t[-1])
    inside = np.linspace(start, stop, max(2000, 20 * angle.x.size))
    speed = angle(inside, 1)
    if speed.min() <= 0:
        raise ValueError("the shaft stops or reverses inside the record")
    if samples_per_turn < 2:
        raise ValueError("samples_per_turn must be at least 2")
    limit = 0.45 * samples_per_turn * speed.min()
    if limit < 0.45 * fs:
        x = sosfiltfilt(butter(8, limit, fs=fs, output="sos"), x)
    first = np.ceil(angle(start) * samples_per_turn - 1e-9)
    last = np.floor(angle(stop) * samples_per_turn + 1e-9)
    theta = np.arange(first, last + 1) / samples_per_turn
    when = np.interp(theta, angle(inside), inside)
    for _ in range(4):  # Newton steps refine the starting guess
        when -= (angle(when) - theta) / angle(when, 1)
    return theta, CubicSpline(t, x)(np.clip(when, 0, t[-1]))


def order_spectrum(resampled: np.ndarray, samples_per_turn: int) -> tuple[np.ndarray, np.ndarray]:
    """Return order (events per turn) and amplitude of an angle-sampled signal."""
    x = np.asarray(resampled, dtype=float)
    window = np.hanning(x.size)
    amplitude = 2 * np.abs(np.fft.rfft((x - x.mean()) * window)) / window.sum()
    return np.fft.rfftfreq(x.size, 1 / samples_per_turn), amplitude


def simulate_run_up(
    start_hz: float = 10.0,
    end_hz: float = 30.0,
    order: float = 3.585,
    fs: float = 10_000,
    seconds: float = 8.0,
    noise: float = 0.5,
    seed: int = 0,
) -> tuple[np.ndarray, np.ndarray]:
    """Simulate a steady run-up. Returns vibration and one tachometer pulse per turn."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(fs * seconds)) / fs
    turns = start_hz * t + (end_hz - start_hz) * t**2 / (2 * seconds)
    vibration = np.sin(2 * np.pi * order * turns) + noise * rng.standard_normal(t.size)
    k = np.arange(np.floor(turns[-1]) + 1)
    rate = (end_hz - start_hz) / seconds
    if rate == 0:
        return vibration, k / start_hz
    return vibration, (-start_hz + np.sqrt(start_hz**2 + 2 * rate * k)) / rate
