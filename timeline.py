import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

tasks = [
    ("Research",          0,  5),
    ("Literature Review", 4,  6),
    ("System Design",     9,  8),
    ("Implementation",   16, 10),
    ("Experiments",      25,  7),
    ("Evaluation",       31,  5),
    ("Analysis",         35,  6),
    ("Report Writing",   40,  8),
]

fig, ax = plt.subplots(figsize=(12, 5))

bar_color = "#E8811A"
y_positions = range(len(tasks) - 1, -1, -1)

for i, (label, start, duration) in enumerate(tasks):
    y = len(tasks) - 1 - i
    ax.barh(y, duration, left=start, height=0.5,
            color=bar_color, edgecolor="none")

ax.set_yticks(list(y_positions))
ax.set_yticklabels([t[0] for t in tasks], fontsize=11)
ax.set_xlabel("Weeks", fontsize=11)
ax.set_xlim(0, 50)
ax.set_xticks(range(0, 51, 5))
ax.set_xticklabels([f"Week {i//5 + 1}" if i > 0 else "Start" 
                    for i in range(0, 51, 5)], fontsize=9, rotation=30, ha="right")

ax.grid(axis="x", linestyle="--", alpha=0.4, zorder=0)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="y", length=0)

plt.title("Project Timeline — AdversarialMAS", fontsize=13, fontweight="bold", pad=15)
plt.tight_layout()
plt.savefig("timeline.png", dpi=150, bbox_inches="tight")
plt.show()
print("Saved: timeline.png")