"""Run the example, print the results and save the figure in docs/."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from angular_resampling import order_spectrum, resample_to_angle, shaft_angle, simulate_run_up

RED, INK, GREY = "#7b1931", "#1a1b1e", "#8a8d93"
plt.rcParams.update(
    {
        "axes.prop_cycle": plt.cycler(color=[RED, INK, GREY]),
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlelocation": "left",
        "legend.frameon": False,
        "font.size": 10,
    }
)

fs, order = 10_000, 3.585
x, pulses = simulate_run_up(order=order, fs=fs)
_, y = resample_to_angle(x, fs, shaft_angle(pulses), 64)
hz, by_time = order_spectrum(x, fs)
orders, by_angle = order_spectrum(y, 64)
print(f"speed rises from 10 to 30 turns per second, fault at order {order}")
print(f"peak found at order {orders[by_angle.argmax()]:.3f}")
print(f"peak height sampled by time {by_time.max():.2f}, by angle {by_angle.max():.2f} (true 1.00)")
fig, axes = plt.subplots(2, 1, figsize=(8, 5.4))
axes[0].plot(hz, by_time, lw=1)
axes[0].set(xlim=(0, 200), ylim=(0, 1.1), xlabel="Frequency (Hz)", ylabel="Amplitude")
axes[0].set_title("Sampled by time: the fault is smeared")
axes[1].plot(orders, by_angle, lw=1)
axes[1].set(xlim=(0, 10), ylim=(0, 1.1), xlabel="Order (events per turn)", ylabel="Amplitude")
axes[1].set_title("Sampled by shaft angle: one clear line")
out = Path(__file__).resolve().parents[1] / "docs" / "figure.png"
out.parent.mkdir(exist_ok=True)
fig.tight_layout()
fig.savefig(out, dpi=150)
