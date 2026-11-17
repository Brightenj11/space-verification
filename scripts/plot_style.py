"""Shared font sizes so every figure matches the pitch/energy heatmap. `import plot_style` before plotting."""
import matplotlib.pyplot as plt

FS = 14  # ticks, legend, annotations
LABEL_FS = 16  # titles and axis labels

plt.rcParams.update({
    "font.size": FS,
    "axes.titlesize": LABEL_FS,
    "axes.labelsize": LABEL_FS,
    "xtick.labelsize": FS,
    "ytick.labelsize": FS,
    "legend.fontsize": FS,
    "legend.title_fontsize": FS,
})
