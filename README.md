# Angular Resampling Toolkit

[![tests](https://github.com/dr-modestagitonga/angular-resampling-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/dr-modestagitonga/angular-resampling-toolkit/actions/workflows/tests.yml)
[![licence: MIT](https://img.shields.io/badge/licence-MIT-7b1931.svg)](LICENSE)

**Resampling vibration by shaft angle so bearing faults can be found when speed changes.**

A normal spectrum assumes the shaft turns at a constant speed. During a run-up, or on a machine whose speed wanders, a fault spreads across many frequencies and disappears. It still happens a fixed number of times per turn, so sampling by shaft angle in place of time gathers it back into one line.

![Result of the example](docs/figure.png)

## Install

```bash
git clone https://github.com/dr-modestagitonga/angular-resampling-toolkit.git
cd angular-resampling-toolkit
pip install -e ".[dev]"
```

Python 3.10 or later.

## Use

```python
from angular_resampling import order_spectrum, resample_to_angle, shaft_angle, simulate_run_up

signal, pulses = simulate_run_up(start_hz=10, end_hz=30, order=3.585)
turns, by_angle = resample_to_angle(signal, 10_000, shaft_angle(pulses), samples_per_turn=64)
order, amplitude = order_spectrum(by_angle, 64)
print(round(order[amplitude.argmax()], 2))  # close to 3.585
```

Run `python examples/demo.py` to redraw the figure. It prints:

```text
speed rises from 10 to 30 turns per second, fault at order 3.585
peak found at order 3.585
peak height sampled by time 0.09, by angle 1.00 (true 1.00)
```

## How it is checked

- A fault order is recovered in position and height while speed triples.
- Resampled values match the exact signal within 1%.
- Content above the angular sampling limit is removed and does not return as a false order.
- At constant speed, time and angle sampling give the same answer.

Run the checks with `pytest`.

## Limits

- It needs a tachometer or keyphasor signal. Speed is not estimated from the vibration itself.
- The anti-alias filter is set for the slowest speed in the record, so very wide speed ranges lose high orders. Split such records.
- The shaft must not stop or reverse.

## Background

This project relates to bearing diagnosis under changing speed, part of my MSc at the University of Nairobi. It is new code written in 2026 with simulated examples. It does not contain thesis code, plant records or research data.

## References

- Fyfe, K. R. and Munck, E. D. S. (1997). Analysis of computed order tracking. *Mechanical Systems and Signal Processing*, 11(2), 187-205.

## Author

**Dr. Modesta Gitonga**, Senior Lecturer in Mechanical Engineering, JKUAT, Kenya
[ORCID](https://orcid.org/0009-0000-1687-0674) · [GitHub](https://github.com/dr-modestagitonga) · [LinkedIn](https://www.linkedin.com/in/dr-modesta-nkatha-b49b52457/)

Code, tests and documentation were prepared with help from Claude, an AI assistant by Anthropic. The author is responsible for the work.

To cite it, use the "Cite this repository" button on GitHub or [CITATION.cff](CITATION.cff). Released under the [MIT Licence](LICENSE).
