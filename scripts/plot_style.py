"""Shared font sizes so every figure matches the pitch/energy heatmap. `import plot_style` before plotting."""
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

FS = 20  # ticks, legend, annotations
LABEL_FS = 22  # titles and axis labels

plt.rcParams.update({
    "font.size": FS,
    "axes.titlesize": LABEL_FS,
    "axes.labelsize": LABEL_FS,
    "xtick.labelsize": FS,
    "ytick.labelsize": FS,
    "legend.fontsize": FS,
    "legend.title_fontsize": FS,
    "lines.linewidth": 5,  # default 1.5
    "lines.markersize": 9,  # default 6
})

# muted ordered palette, blue -> light blue -> sand -> orange -> red (pitch-angle curves, pitch/energy heatmap)
CMAP = LinearSegmentedColormap.from_list(
    "pitch", ["#2b4c8c", "#4a7fc1", "#8fb3d9", "#f0d080", "#eb9a3f", "#d8612c", "#a8263e"])
