"""Charte graphique BIXI partagée pour les exports PNG haute résolution (Canva-ready)."""

from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt

# Palette BIXI moderne clair (adaptée à des slides blanches ou gris très pâle)
BIXI_RED = "#E31837"
BIXI_RED_DARK = "#B91C1C"
BIXI_RED_SOFT = "#FDA4AF"

SLATE_DARK = "#1E293B"
SLATE_BODY = "#334155"
SLATE_MUTED = "#64748B"

BLUE_ACCENT = "#0EA5E9"
BLUE_DARK = "#0369A1"
BLUE_SOFT = "#BAE6FD"

TEAL_OK = "#10B981"
TEAL_DARK = "#047857"

AMBER_WARN = "#F59E0B"
AMBER_DARK = "#B45309"

LIGHT_GRAY = "#E2E8F0"
BG_CARD = "#F8FAFC"
WHITE = "#FFFFFF"


def apply_bixi_theme() -> None:
    """Configure Matplotlib avec le style épuré BIXI (300 DPI, sans bordures superflues)."""
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "font.size": 10.5,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlecolor": SLATE_DARK,
        "axes.titlepad": 12,
        "axes.labelsize": 10.5,
        "axes.labelweight": "bold",
        "axes.labelcolor": SLATE_DARK,
        "axes.edgecolor": LIGHT_GRAY,
        "axes.linewidth": 0.9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.axisbelow": True,
        "axes.facecolor": "none",
        "figure.facecolor": "none",
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "xtick.color": SLATE_MUTED,
        "ytick.color": SLATE_MUTED,
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        "grid.color": LIGHT_GRAY,
        "grid.linestyle": "--",
        "grid.linewidth": 0.7,
        "grid.alpha": 0.75,
        "legend.frameon": False,
        "legend.fontsize": 9.5,
        "legend.labelcolor": SLATE_BODY,
    })


def save_chart(fig: plt.Figure, output_path: Path | str, pad_inches: float = 0.18) -> Path:
    """Sauvegarde une figure en PNG 300 DPI sur fond transparent et ferme la figure."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        out,
        dpi=300,
        transparent=True,
        bbox_inches="tight",
        pad_inches=pad_inches,
    )
    plt.close(fig)
    return out


def style_title_subtitle(ax_or_fig, title: str, subtitle: str = "", y_title: float = 1.02) -> None:
    """Ajoute un titre + sous-titre harmonisés sur une figure ou un axe."""
    if isinstance(ax_or_fig, plt.Figure):
        ax_or_fig.suptitle(
            title,
            fontsize=14.5,
            fontweight="bold",
            color=SLATE_DARK,
            x=0.02,
            y=y_title,
            ha="left",
        )
        if subtitle:
            ax_or_fig.text(
                0.02,
                y_title - 0.078,
                subtitle,
                fontsize=10,
                color=SLATE_MUTED,
                ha="left",
                transform=ax_or_fig.transFigure,
            )
    else:
        ax_or_fig.set_title(title, loc="left", fontsize=13, fontweight="bold", color=SLATE_DARK, pad=18 if subtitle else 10)
        if subtitle:
            ax_or_fig.text(
                0.0,
                1.02,
                subtitle,
                transform=ax_or_fig.transAxes,
                fontsize=9.5,
                color=SLATE_MUTED,
                ha="left",
            )
