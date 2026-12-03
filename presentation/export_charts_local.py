"""Export local (Windows, sans Spark) des 9 visuels Canva 300 DPI + extraction des PNG des notebooks."""

from __future__ import annotations

import base64
import json
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np

from chart_theme import (
    AMBER_WARN,
    BG_CARD,
    BIXI_RED,
    BIXI_RED_DARK,
    BIXI_RED_SOFT,
    BLUE_ACCENT,
    BLUE_DARK,
    LIGHT_GRAY,
    SLATE_BODY,
    SLATE_DARK,
    SLATE_MUTED,
    TEAL_OK,
    WHITE,
    apply_bixi_theme,
    save_chart,
    style_title_subtitle,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = Path(__file__).resolve().parent / "assets"
RAW_NOTEBOOK_DIR = ASSETS_DIR / "raw_from_notebooks"


def export_01_pipeline_architecture() -> Path:
    """01 — Architecture Big Data de bout en bout (5 étapes + flèches)."""
    fig, ax = plt.subplots(figsize=(13.5, 4.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 34)
    ax.axis("off")

    ax.text(
        1.5, 31.5,
        "Architecture Big Data : de l'historique brut BIXI aux alertes temps réel",
        fontsize=14, fontweight="bold", color=SLATE_DARK, va="top",
    )
    ax.text(
        1.5, 28.0,
        "Pipeline distribué Apache Spark · HDFS · Spark MLlib · Structured Streaming",
        fontsize=10, color=SLATE_MUTED, va="top",
    )

    blocks = [
        {
            "x": 1.5, "w": 17.0, "color": SLATE_DARK, "badge": "1. SOURCES",
            "title": "Données brutes",
            "lines": ["Trajets BIXI 2026", "9,50 M lignes (1,86 Go)", "+", "Pluviométrie Montréal"],
        },
        {
            "x": 21.5, "w": 17.5, "color": BLUE_DARK, "badge": "2. SPARK ETL",
            "title": "Nettoyage & Lags",
            "lines": ["Filtrage -> 9,33 M trajets", "Agrégation station × heure", "Jointure pluie horaire", "Lags Window (1h, 24h)"],
        },
        {
            "x": 42.0, "w": 17.0, "color": TEAL_OK, "badge": "3. HDFS PARQUET",
            "title": "Stockage préparé",
            "lines": ["df_features.parquet", "1,20 M obs. horaires", "14 variables explicatives", "Split chrono 70 / 15 / 15"],
        },
        {
            "x": 62.0, "w": 17.5, "color": BIXI_RED, "badge": "4. SPARK MLLIB",
            "title": "Pipeline Bi-cible",
            "lines": ["StringIndexer + Vector", "2 × GBTRegressor", "(maxDepth=7, maxIter=25)", "CV temporelle 2 plis"],
        },
        {
            "x": 82.5, "w": 16.0, "color": AMBER_WARN, "badge": "5. STREAMING",
            "title": "Alertes Live",
            "lines": ["readStream (CSV / HDFS)", "Prédiction départs/arriv.", "Flux net = Arr − Dép", "Alerte si |flux| ≥ 5/h"],
        },
    ]

    box_y, box_h = 3.0, 21.0
    for idx, b in enumerate(blocks):
        card = FancyBboxPatch(
            (b["x"], box_y), b["w"], box_h,
            boxstyle="round,pad=0.35,rounding_size=1.2",
            facecolor=WHITE, edgecolor=b["color"], linewidth=1.8,
        )
        ax.add_patch(card)

        header = FancyBboxPatch(
            (b["x"], box_y + box_h - 4.4), b["w"], 4.4,
            boxstyle="round,pad=0.35,rounding_size=1.0",
            facecolor=b["color"], edgecolor=b["color"], linewidth=1.0,
        )
        ax.add_patch(header)

        cx = b["x"] + b["w"] / 2
        ax.text(cx, box_y + box_h - 2.2, b["badge"], fontsize=8.8, fontweight="bold", color=WHITE, ha="center", va="center")
        ax.text(cx, box_y + box_h - 6.8, b["title"], fontsize=10.5, fontweight="bold", color=SLATE_DARK, ha="center", va="center")

        y_line = box_y + box_h - 10.3
        for ln in b["lines"]:
            ax.text(cx, y_line, ln, fontsize=8.5, color=SLATE_BODY, ha="center", va="center")
            y_line -= 2.9

        if idx < len(blocks) - 1:
            x_start = b["x"] + b["w"] + 0.55
            x_end = blocks[idx + 1]["x"] - 0.55
            ym = box_y + box_h / 2
            ax.annotate(
                "", xy=(x_end, ym), xytext=(x_start, ym),
                arrowprops=dict(arrowstyle="-|>,head_width=0.45,head_length=0.55", lw=2.0, color=SLATE_MUTED),
            )

    return save_chart(fig, ASSETS_DIR / "01_pipeline_architecture.png")


def export_02_funnel_volume_data() -> Path:
    """02 — Transformation volumétrique : des trajets bruts au split ML."""
    fig, ax = plt.subplots(figsize=(10.5, 4.8))

    labels = [
        "Jeu de Test (16–28 juin)",
        "Jeu de Validation (3–15 juin)",
        "Jeu d'Entraînement (Janv.–2 juin)",
        "Table horaire station × heure",
        "Trajets nettoyés (valides)",
        "Trajets bruts BIXI 2026",
    ]
    values = [176_880, 181_762, 840_426, 1_199_068, 9_328_191, 9_504_051]
    colors = [AMBER_WARN, BLUE_ACCENT, TEAL_OK, SLATE_DARK, BIXI_RED, BIXI_RED_SOFT]
    notes = [
        "176 880 obs. (14,8 %)",
        "181 762 obs. (15,2 %)",
        "840 426 obs. (70,1 %)",
        "1 199 068 obs. (14 features)",
        "9 328 191 trajets (98,15 % conservés)",
        "9 504 051 trajets (1,86 Go CSV)",
    ]

    y = np.arange(len(labels))
    bars = ax.barh(y, values, height=0.62, color=colors, edgecolor="none")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10, fontweight="bold", color=SLATE_DARK)
    ax.set_xscale("log")
    ax.set_xlim(80_000, 55_000_000)
    ax.xaxis.grid(True)
    ax.set_xlabel("Nombre d'enregistrements (échelle logarithmique)")

    for bar, note in zip(bars, notes):
        w = bar.get_width()
        ax.text(
            w * 1.12,
            bar.get_y() + bar.get_height() / 2,
            note,
            va="center", ha="left", fontsize=9.5, fontweight="bold", color=SLATE_DARK,
        )

    ax.axhline(2.5, color=LIGHT_GRAY, linestyle="--", linewidth=1.2)
    ax.text(90_000, 2.62, "Découpage chronologique du Parquet", fontsize=8.5, color=SLATE_MUTED, style="italic")

    style_title_subtitle(
        ax,
        "Volumétrie du pipeline : de 9,50 M de trajets au jeu d'entraînement",
        "Agrégation spatio-temporelle sans perte d'information clé et séparation chronologique stricte",
    )
    fig.tight_layout()
    return save_chart(fig, ASSETS_DIR / "02_funnel_volume_data.png")


def export_03_top_arrondissements() -> Path:
    """03 — Top 8 arrondissements : départs vs arrivées et déséquilibre moyen."""
    arrs = [
        "Verdun",
        "Côte-des-Neiges - NDG",
        "Mercier - Hochelaga-Mais.",
        "Villeray–St-Michel–Parc-Ex",
        "Le Sud-Ouest",
        "Rosemont - La Petite-Patrie",
        "Ville-Marie",
        "Le Plateau-Mont-Royal",
    ]
    departs = np.array([106_387, 167_237, 193_528, 220_522, 338_015, 638_435, 1_079_236, 1_569_022]) / 1e6
    arrivees = np.array([100_384, 119_702, 190_412, 183_943, 357_237, 526_483, 1_082_748, 1_316_271]) / 1e6
    deseq = [1.77, 1.72, 1.92, 1.74, 2.11, 2.07, 2.67, 2.61]

    fig, ax = plt.subplots(figsize=(11.2, 5.4))
    y = np.arange(len(arrs))
    h = 0.36

    b1 = ax.barh(y + h / 2, departs, height=h, color=BIXI_RED, label="Total départs")
    b2 = ax.barh(y - h / 2, arrivees, height=h, color=BLUE_ACCENT, label="Total arrivées")

    ax.set_yticks(y)
    ax.set_yticklabels(arrs, fontsize=10, fontweight="bold", color=SLATE_DARK)
    ax.set_xlabel("Volume cumulé (millions de trajets)")
    ax.set_xlim(0, 2.05)
    ax.xaxis.grid(True)

    for i, (dep, arr, d) in enumerate(zip(departs, arrivees, deseq)):
        vmax = max(dep, arr)
        label_txt = f"{dep:.2f}M dép. / {arr:.2f}M arr.   (|Δ| moy. = {d:.2f}/h)"
        ax.text(vmax + 0.03, y[i], label_txt, va="center", ha="left", fontsize=8.8, color=SLATE_BODY)

    ax.legend(loc="lower right", ncol=2)
    style_title_subtitle(
        ax,
        "Concentration spatiale : 2 arrondissements dominent le réseau",
        "Plateau-Mont-Royal et Ville-Marie cumulent le plus fort volume et un déséquilibre moyen > 2,6 vélos/h",
    )
    fig.tight_layout()
    return save_chart(fig, ASSETS_DIR / "03_top_arrondissements.png")


def export_04_stations_deficitaires_matin() -> Path:
    """04 — Top 10 stations les plus déficitaires le matin en semaine (7h–9h)."""
    stations = [
        "St-Hubert / Duluth",
        "Dorion / Gauthier",
        "Fullum / Sherbrooke",
        "Garnier / St-Grégoire",
        "Parc du Pélican (1ère av. / Masson)",
        "de l'Hôtel-de-Ville / Duluth",
        "Boyer / Rosemont",
        "Marquette / Laurier",
        "Messier / du Mont-Royal",
        "Ste-Famille / Prince-Arthur",
    ]
    flux_net = [-5.67, -5.71, -6.13, -6.15, -6.20, -6.21, -6.36, -6.41, -6.48, -6.82]
    arrs = [
        "Plateau", "Plateau", "Plateau", "Plateau", "Rosemont",
        "Plateau", "Rosemont", "Plateau", "Plateau", "Plateau",
    ]
    colors = [BIXI_RED if a == "Plateau" else BLUE_ACCENT for a in arrs]

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    y = np.arange(len(stations))

    bars = ax.barh(y, flux_net, height=0.6, color=colors)
    ax.axvline(0, color=SLATE_DARK, linewidth=1.1)
    ax.set_yticks(y)
    ax.set_yticklabels(stations, fontsize=9.8, fontweight="bold", color=SLATE_DARK)
    ax.set_xlim(-7.8, 0.35)
    ax.set_xlabel("Flux net moyen (arrivées − départs par heure, 7h–9h en semaine)")
    ax.xaxis.grid(True)

    for bar, val in zip(bars, flux_net):
        ax.text(
            val - 0.12,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.2f}",
            va="center", ha="right", fontsize=9.2, fontweight="bold", color=SLATE_DARK,
        )

    legend_handles = [
        patches.Patch(color=BIXI_RED, label="Le Plateau-Mont-Royal (8 stations / 10)"),
        patches.Patch(color=BLUE_ACCENT, label="Rosemont - La Petite-Patrie (2 stations / 10)"),
    ]
    ax.legend(handles=legend_handles, loc="upper center", bbox_to_anchor=(0.45, -0.15), ncol=2)

    style_title_subtitle(
        ax,
        "Top 10 des stations déficitaires en pointe du matin (7h–9h, semaine)",
        "Érosion rapide des stocks résidentiels vers le centre-ville — besoin critique de rééquilibrage matinal",
    )
    fig.tight_layout()
    return save_chart(fig, ASSETS_DIR / "04_stations_deficitaires_matin.png")


def export_05_impact_pluie() -> Path:
    """05 — Effet de la pluie sur l'activité horaire de jour (7h–20h)."""
    metrics = ["Départs moyens\n(vélos / station / h)", "Arrivées moyennes\n(vélos / station / h)", "Déséquilibre |net_flow|\n(vélos / station / h)"]
    sec_vals = [4.49, 4.11, 2.42]
    pluie_vals = [3.42, 2.99, 2.01]
    pct_diffs = [
        (3.42 - 4.49) / 4.49 * 100,
        (2.99 - 4.11) / 4.11 * 100,
        (2.01 - 2.42) / 2.42 * 100,
    ]

    fig, ax = plt.subplots(figsize=(9.8, 4.8))
    x = np.arange(len(metrics))
    w = 0.33

    b_sec = ax.bar(x - w / 2, sec_vals, width=w, color=BIXI_RED, label="Temps sec (0 mm · 695 796 obs.)")
    b_pluie = ax.bar(x + w / 2, pluie_vals, width=w, color=BLUE_ACCENT, label="Pluie (> 0 mm · 214 134 obs.)")

    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=10, fontweight="bold", color=SLATE_DARK)
    ax.set_ylim(0, 5.5)
    ax.set_ylabel("Moyenne horaire par station")
    ax.yaxis.grid(True)

    for bar, val in zip(b_sec, sec_vals):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.1, f"{val:.2f}", ha="center", va="bottom", fontsize=10, fontweight="bold", color=SLATE_DARK)

    for bar, val, pct in zip(b_pluie, pluie_vals, pct_diffs):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.1, f"{val:.2f}\n({pct:+.1f} %)", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=BLUE_DARK)

    ax.legend(loc="upper right")
    style_title_subtitle(
        ax,
        "Impact des précipitations sur la demande BIXI (heures de jour 7h–20h)",
        "Requête Spark SQL sur 909 930 observations station × heure : recul de 24 % à 27 % sous la pluie",
    )
    fig.tight_layout()
    return save_chart(fig, ASSETS_DIR / "05_impact_pluie.png")


def export_06_chronological_split_cv() -> Path:
    """06 — Découpage chronologique Train / Val / Test et Expanding-Window CV."""
    fig, ax = plt.subplots(figsize=(11.5, 4.3))
    ax.set_xlim(0, 100)
    ax.set_ylim(0.2, 3.8)
    ax.axis("off")

    ax.text(0, 3.65, "Validation temporelle sans fuite de données (Split & Expanding-Window CV)", fontsize=13.5, fontweight="bold", color=SLATE_DARK)
    ax.text(0, 3.32, "Respect strict de l'ordre chronologique — contrairement à un randomSplit classique", fontsize=9.8, color=SLATE_MUTED)

    rows = [
        ("Découpage final", 2.45, [
            (20, 68, TEAL_OK, "Train : Janv. → 2 juin\n840 426 obs. (70,1 %)"),
            (68, 84, AMBER_WARN, "Val : 3–15 juin\n181 762 (15,2 %)"),
            (84, 99, BIXI_RED, "Test : 16–28 juin\n176 880 (14,8 %)"),
        ]),
        ("CV Pli 1", 1.55, [
            (20, 52, TEAL_OK, "Entraînement : Janv. → 15 mai"),
            (52, 68, BLUE_ACCENT, "Val Pli 1 : 16 mai → 2 juin"),
            (68, 99, LIGHT_GRAY, "Réservé (hors pli)"),
        ]),
        ("CV Pli 2", 0.65, [
            (20, 68, TEAL_OK, "Entraînement étendu : Janv. → 2 juin"),
            (68, 84, BLUE_ACCENT, "Val Pli 2 : 3 → 15 juin"),
            (84, 99, LIGHT_GRAY, "Test figé (16–28 juin)"),
        ]),
    ]

    for row_label, y0, segments in rows:
        ax.text(1, y0 + 0.28, row_label, fontsize=10.5, fontweight="bold", color=SLATE_DARK, va="center")
        for x0, x1, col, txt in segments:
            rect = FancyBboxPatch(
                (x0, y0), (x1 - x0) - 0.5, 0.56,
                boxstyle="round,pad=0.05,rounding_size=0.12",
                facecolor=col, edgecolor=WHITE, linewidth=1.2,
            )
            ax.add_patch(rect)
            txt_col = SLATE_DARK if col in (LIGHT_GRAY, AMBER_WARN) else WHITE
            ax.text((x0 + x1 - 0.5) / 2, y0 + 0.28, txt, fontsize=8.4, fontweight="bold", color=txt_col, ha="center", va="center")

    return save_chart(fig, ASSETS_DIR / "06_chronological_split_cv.png")


def export_07_model_comparison_val() -> Path:
    """07 — Comparaison LR vs RF vs GBT sur le jeu de validation (RMSE & R²)."""
    models = ["LinearRegression", "RandomForest", "GBTRegressor"]
    rmse_dep = [3.7482, 3.5438, 3.5022]
    rmse_arr = [3.9042, 3.7383, 3.7088]
    r2_dep = [0.5108, 0.5626, 0.5728]
    r2_arr = [0.5100, 0.5507, 0.5578]

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.7))
    x = np.arange(len(models))
    w = 0.34

    # Panneau gauche : RMSE (plus bas = meilleur)
    b1 = axes[0].bar(x - w / 2, rmse_dep, width=w, color=BIXI_RED, label="Départs")
    b2 = axes[0].bar(x + w / 2, rmse_arr, width=w, color=BLUE_ACCENT, label="Arrivées")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(models, fontsize=10, fontweight="bold", color=SLATE_DARK)
    axes[0].set_ylim(3.0, 4.15)
    axes[0].set_ylabel("RMSE Validation (plus bas = meilleur)")
    axes[0].yaxis.grid(True)
    axes[0].set_title("Erreur RMSE sur Validation", loc="left", fontsize=11.5)
    for bars in (b1, b2):
        for bar in bars:
            v = bar.get_height()
            axes[0].text(bar.get_x() + bar.get_width() / 2, v + 0.025, f"{v:.3f}", ha="center", va="bottom", fontsize=9, fontweight="bold", color=SLATE_DARK)
    axes[0].annotate(
        "-6,6 % RMSE vs baseline",
        xy=(2 - w / 2, 3.59), xytext=(1.68, 3.98),
        arrowprops=dict(arrowstyle="->", color=TEAL_OK, lw=1.8, connectionstyle="arc3,rad=0.15"),
        fontsize=9.2, fontweight="bold", color=TEAL_OK, ha="center",
        bbox=dict(boxstyle="round,pad=0.25", facecolor=WHITE, edgecolor=TEAL_OK, alpha=0.95),
    )

    # Panneau droit : R² (plus haut = meilleur)
    b3 = axes[1].bar(x - w / 2, r2_dep, width=w, color=BIXI_RED, label="Départs")
    b4 = axes[1].bar(x + w / 2, r2_arr, width=w, color=BLUE_ACCENT, label="Arrivées")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(models, fontsize=10, fontweight="bold", color=SLATE_DARK)
    axes[1].set_ylim(0.44, 0.62)
    axes[1].set_ylabel("R² Validation (plus haut = meilleur)")
    axes[1].yaxis.grid(True)
    axes[1].set_title("Variance expliquée R² sur Validation", loc="left", fontsize=11.5)
    for bars in (b3, b4):
        for bar in bars:
            v = bar.get_height()
            axes[1].text(bar.get_x() + bar.get_width() / 2, v + 0.004, f"{v:.3f}", ha="center", va="bottom", fontsize=9, fontweight="bold", color=SLATE_DARK)
    axes[1].legend(loc="upper left", ncol=2)

    style_title_subtitle(
        fig,
        "Benchmark Spark MLlib sur Validation (3–15 juin 2026)",
        "Les modèles par arbres capturent les effets non linéaires heure × week-end × station — GBTRegressor retenu",
        y_title=1.04,
    )
    fig.tight_layout()
    return save_chart(fig, ASSETS_DIR / "07_model_comparison_val.png")


def export_08_cv_grid_heatmap_test() -> Path:
    """08 — Grille CV temporelle GBT + Métriques finales hors-échantillon (Test)."""
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 4.8), gridspec_kw={"width_ratios": [1.05, 1.15]})

    # Gauche : Grille hyperparamètres
    configs = [
        "maxDepth=5, maxIter=15\n(39,1 s)",
        "maxDepth=5, maxIter=25\n(50,4 s)",
        "maxDepth=7, maxIter=15\n(44,0 s)",
        "maxDepth=7, maxIter=25 ★\n(62,1 s)",
    ]
    rmse_mean = [3.4269, 3.3446, 3.3198, 3.2750]
    bar_cols = [SLATE_MUTED, SLATE_MUTED, BLUE_ACCENT, BIXI_RED]
    y = np.arange(len(configs))

    bars = axes[0].barh(y, rmse_mean, height=0.55, color=bar_cols)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(configs, fontsize=9.3, fontweight="bold", color=SLATE_DARK)
    axes[0].set_xlim(3.10, 3.53)
    axes[0].set_xlabel("RMSE moyenne (CV temporelle 2 plis)")
    axes[0].xaxis.grid(True)
    axes[0].set_title("Réglage GBT (ParamGridBuilder)", loc="left", fontsize=11.5)
    for bar, v in zip(bars, rmse_mean):
        axes[0].text(v + 0.008, bar.get_y() + bar.get_height() / 2, f"{v:.4f}", va="center", ha="left", fontsize=9.5, fontweight="bold", color=SLATE_DARK)

    # Droite : Métriques finales sur Test (16-28 juin)
    targets = ["Départs\n(departures)", "Arrivées\n(arrivals)", "Flux net déduit\n(net_flow)"]
    rmse_t = [3.2545, 3.5185, 3.9704]
    mae_t = [2.0711, 2.2075, 2.4611]
    r2_t = [0.5867, 0.5882, 0.1440]

    x = np.arange(len(targets))
    w = 0.34
    b_rmse = axes[1].bar(x - w / 2, rmse_t, width=w, color=SLATE_DARK, label="RMSE")
    b_mae = axes[1].bar(x + w / 2, mae_t, width=w, color=BIXI_RED, label="MAE (vélos/h)")

    axes[1].set_xticks(x)
    axes[1].set_xticklabels(targets, fontsize=9.8, fontweight="bold", color=SLATE_DARK)
    axes[1].set_ylim(0, 4.8)
    axes[1].set_ylabel("Erreur (vélos / station / heure)")
    axes[1].yaxis.grid(True)
    axes[1].set_title("Évaluation finale hors-échantillon (Test)", loc="left", fontsize=11.5)

    for bar, v in zip(b_rmse, rmse_t):
        axes[1].text(bar.get_x() + bar.get_width() / 2, v + 0.08, f"{v:.2f}", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=SLATE_DARK)
    for bar, v in zip(b_mae, mae_t):
        axes[1].text(bar.get_x() + bar.get_width() / 2, v + 0.08, f"{v:.2f}", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=BIXI_RED)

    for xi, r2v in zip(x, r2_t):
        axes[1].text(
            xi, max(rmse_t[xi], mae_t[xi]) + 0.42,
            f"R² = {r2v:.3f}", ha="center", va="bottom",
            fontsize=9, fontweight="bold", color=BLUE_DARK,
            bbox=dict(boxstyle="round,pad=0.22", facecolor=BG_CARD, edgecolor=LIGHT_GRAY),
        )

    axes[1].legend(loc="upper left", ncol=2)

    style_title_subtitle(
        fig,
        "Optimisation CV temporelle & performance finale sur Test (16–28 juin 2026)",
        "Erreur moyenne de ~2,1 vélos/h sur les départs et ~2,2 vélos/h sur les arrivées (R² ≈ 0,59)",
        y_title=1.04,
    )
    fig.tight_layout()
    return save_chart(fig, ASSETS_DIR / "08_cv_grid_heatmap_test.png")


def export_09_streaming_alerts_summary() -> Path:
    """09 — Résultats Structured Streaming (16h–18h) : répartition alertes & Top 8 critiques."""
    fig, axes = plt.subplots(1, 2, figsize=(13.0, 5.0), gridspec_kw={"width_ratios": [0.9, 1.35]})

    # Gauche : Donut des 2 577 événements
    counts = [2410, 116, 51]
    legend_labels = [
        "OK (|flux| < 5) : 2 410 (93,5 %)",
        "Alerte Pénurie (Ajouter vélos) : 116 (4,5 %)",
        "Alerte Surplus (Retirer vélos) : 51 (2,0 %)",
    ]
    cols = [TEAL_OK, BIXI_RED, BLUE_ACCENT]

    wedges, _ = axes[0].pie(
        counts,
        colors=cols,
        startangle=135,
        wedgeprops=dict(width=0.40, edgecolor=WHITE, linewidth=2),
    )
    axes[0].text(0, 0.08, "2 577", fontsize=18, fontweight="bold", color=SLATE_DARK, ha="center", va="center")
    axes[0].text(0, -0.17, "station × heure\n(16h–18h)", fontsize=9, color=SLATE_MUTED, ha="center", va="center")
    axes[0].legend(
        wedges, legend_labels,
        loc="upper center", bbox_to_anchor=(0.5, -0.02),
        fontsize=9.2, frameon=False,
    )
    axes[0].set_title("Répartition des alertes détectées", loc="left", fontsize=11.5)

    # Droite : Top 8 stations critiques (flux net prédit vs réel)
    stations = [
        "St-Grégoire / Chr.-Colomb (18h)",
        "Charles-Biddle / Atwater (17h)",
        "de l'Esplanade / Rachel (18h)",
        "Mansfield / Ste-Catherine (17h)",
        "Robert-Bourassa / Ste-Cath. (17h)",
        "St-Dominique / St-Viateur (17h)",
        "Square-Victoria / Viger (17h)",
        "Métro Mont-Royal (17h)",
    ]
    pred_flux = [13.4, 14.1, 21.2, -17.6, -20.5, -20.6, -27.1, -31.0]
    real_flux = [10.0, 13.0, 5.0, -24.0, -40.0, -41.0, -41.0, -6.0]

    y = np.arange(len(stations))
    bar_cols = [BLUE_ACCENT if v > 0 else BIXI_RED for v in pred_flux]

    axes[1].barh(y, pred_flux, height=0.56, color=bar_cols, alpha=0.88, label="Flux net prédit (Streaming)")
    axes[1].scatter(real_flux, y, color=SLATE_DARK, s=55, zorder=5, label="Flux net réel observé")
    axes[1].axvline(0, color=SLATE_DARK, linewidth=1.0)
    axes[1].axvline(-5, color=BIXI_RED_DARK, linestyle=":", linewidth=1.1, alpha=0.7)
    axes[1].axvline(5, color=BLUE_DARK, linestyle=":", linewidth=1.1, alpha=0.7)

    axes[1].set_yticks(y)
    axes[1].set_yticklabels(stations, fontsize=9.2, fontweight="bold", color=SLATE_DARK)
    axes[1].set_xlim(-48, 29)
    axes[1].set_xlabel("Flux net horaire (arrivées − départs) · seuils ±5 vélos/h")
    axes[1].xaxis.grid(True)
    axes[1].set_title("Top stations prioritaires (16 juin 2026)", loc="left", fontsize=11.5)

    for yi, pv in zip(y, pred_flux):
        offset = 0.8 if pv > 0 else -0.8
        ha = "left" if pv > 0 else "right"
        axes[1].text(pv + offset, yi, f"{pv:+.1f}", va="center", ha=ha, fontsize=8.5, fontweight="bold", color=SLATE_DARK)

    axes[1].legend(loc="lower left", fontsize=8.8)

    style_title_subtitle(
        fig,
        "Déploiement Spark Structured Streaming : simulation pointe du soir (16h–18h)",
        "3 micro-batchs chronologiques · 167 alertes actionnables émises (116 pénuries, 51 surplus)",
        y_title=1.04,
    )
    fig.tight_layout()
    return save_chart(fig, ASSETS_DIR / "09_streaming_alerts_summary.png")


def extract_notebook_images() -> list[Path]:
    """Extrait les PNG déjà intégrés dans P1 et P2 vers assets/raw_from_notebooks/."""
    RAW_NOTEBOOK_DIR.mkdir(parents=True, exist_ok=True)
    extracted: list[Path] = []
    notebooks = [
        ("p1", ROOT_DIR / "Projetfinal-P1-Equipe3.ipynb"),
        ("p2", ROOT_DIR / "Projetfinal-P2-Equipe3.ipynb"),
    ]
    for prefix, nb_path in notebooks:
        if not nb_path.exists():
            continue
        nb = json.loads(nb_path.read_text(encoding="utf-8"))
        for cell_idx, cell in enumerate(nb.get("cells", [])):
            fig_idx = 0
            for out in cell.get("outputs", []):
                data = out.get("data", {})
                if "image/png" in data:
                    fig_idx += 1
                    b64 = data["image/png"]
                    if isinstance(b64, list):
                        b64 = "".join(b64)
                    out_file = RAW_NOTEBOOK_DIR / f"{prefix}_cell{cell_idx}_fig{fig_idx}.png"
                    out_file.write_bytes(base64.b64decode(b64))
                    extracted.append(out_file)
    return extracted


def main() -> None:
    apply_bixi_theme()
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    generated = [
        export_01_pipeline_architecture(),
        export_02_funnel_volume_data(),
        export_03_top_arrondissements(),
        export_04_stations_deficitaires_matin(),
        export_05_impact_pluie(),
        export_06_chronological_split_cv(),
        export_07_model_comparison_val(),
        export_08_cv_grid_heatmap_test(),
        export_09_streaming_alerts_summary(),
    ]
    extracted = extract_notebook_images()

    print(f"Visuels générés ({len(generated)}) dans {ASSETS_DIR} :")
    for p in generated:
        print(f"  - {p.name}")
    print(f"Images extraites des notebooks ({len(extracted)}) dans {RAW_NOTEBOOK_DIR} :")
    for p in extracted:
        print(f"  - {p.name}")


if __name__ == "__main__":
    main()
