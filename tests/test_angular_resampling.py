import numpy as np
import pytest

from angular_resampling import (
    order_spectrum,
    pulse_times,
    resample_to_angle,
    shaft_angle,
    simulate_run_up,
)


def test_order_is_recovered_during_a_run_up():
    x, pulses = simulate_run_up(order=3.585)
    _, y = resample_to_angle(x, 10_000, shaft_angle(pulses), 64)
    order, amplitude = order_spectrum(y, 64)
    assert order[amplitude.argmax()] == pytest.approx(3.585, abs=0.01)
    assert amplitude.max() == pytest.approx(1.0, rel=0.08)


def test_angle_sampling_beats_time_sampling_when_speed_changes():
    x, pulses = simulate_run_up()
    _, y = resample_to_angle(x, 10_000, shaft_angle(pulses), 64)
    in_time = order_spectrum(x, 10_000)[1].max()
    in_angle = order_spectrum(y, 64)[1].max()
    assert in_angle > 5 * in_time


def test_constant_speed_gives_the_same_answer_both_ways():
    x, pulses = simulate_run_up(20, 20, order=5.0, noise=0)
    _, y = resample_to_angle(x, 10_000, shaft_angle(pulses), 64)
    order, a = order_spectrum(y, 64)
    hz, b = order_spectrum(x, 10_000)
    assert order[a.argmax()] * 20 == pytest.approx(hz[b.argmax()], abs=0.3)


def test_high_orders_do_not_fold_back():
    x, pulses = simulate_run_up(20, 22, order=50, noise=0)
    _, y = resample_to_angle(x, 10_000, shaft_angle(pulses), 32)
    assert order_spectrum(y, 32)[1].max() < 0.01


def test_resampled_values_match_the_exact_signal():
    x, pulses = simulate_run_up(order=2.0, noise=0)
    theta, y = resample_to_angle(x, 10_000, shaft_angle(pulses), 64)
    middle = slice(200, -200)
    assert np.abs(y - np.sin(2 * np.pi * 2.0 * theta))[middle].max() < 0.01


def test_pulse_times_fall_between_samples():
    fs, t = 1000, np.arange(3000) / 1000
    found = pulse_times(np.sin(2 * np.pi * 7.3 * (t - 0.05)), fs, 0.0)
    assert np.diff(found) == pytest.approx(1 / 7.3, abs=1e-5)


def test_bad_tachometer_records_are_refused():
    with pytest.raises(ValueError):
        shaft_angle([0, 1, 2])
    with pytest.raises(ValueError):
        shaft_angle([0, 1, 1, 2])
