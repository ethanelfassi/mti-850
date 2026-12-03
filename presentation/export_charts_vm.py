"""Export PySpark sur VM Linux des 4 visuels issus des données complètes (df_features.parquet + PipelineModel)."""

from __future__ import annotations

import os
import socket
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

try:
    import findspark
    if os.path.exists("/opt/spark"):
        findspark.init("/opt/spark")
except ImportError:
    pass

from pyspark.ml import PipelineModel
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from chart_theme import (
    BIXI_RED,
    BLUE_ACCENT,
    BLUE_DARK,
    LIGHT_GRAY,
    SLATE_BODY,
    SLATE_DARK,
    SLATE_MUTED,
    TEAL_OK,
    apply_bixi_theme,
    save_chart,
    style_title_subtitle,
)

ASSETS_DIR = Path(__file__).resolve().parent / "assets"

FEATURE_LABELS_FR = {
    "lag_1h_departures": "Départs (h−1)",
    "lag_1h_arrivals": "Arrivées (h−1)",
    "lag_24h_departures": "Départs (h−24)",
    "station_freq_rank": "Rang d'achalandage station",
    "hour": "Heure de la journée",
    "day_of_week": "Jour de la semaine",
    "is_weekend": "Indicateur fin de semaine",
    "month": "Mois",
    "latitude": "Latitude station",
    "longitude": "Longitude station",
    "arrondissement_idx": "Arrondissement",
    "lag_1h_avg_duration_sec": "Durée moyenne (h−1)",
    "rain_mm": "Pluie horaire (mm)",
    "is_raining": "Indicateur de pluie",
}


def is_hdfs_available(host: str = "localhost", port: int = 9000, timeout: float = 1.5) -> bool:
    """Teste si le NameNode HDFS répond sur host:port."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def export_10_hourly_profile(df_data) -> Path:
    """10 — Profil horaire moyen Semaine vs Fin de semaine sur 100 % des observations."""
    hourly_pd = (
        df_data.withColumn(
            "periode",
            F.when(F.col("is_weekend") == 1, "Fin de semaine").otherwise("Semaine"),
        )
        .groupBy("hour", "periode")
        .agg(
            F.avg("departures").alias("moy_departs"),
            F.avg("arrivals").alias("moy_arrivees"),
        )
        .orderBy("hour")
        .toPandas()
    )

    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    sem = hourly_pd[hourly_pd["periode"] == "Semaine"]
    wkd = hourly_pd[hourly_pd["periode"] == "Fin de semaine"]

    ax.plot(sem["hour"], sem["moy_departs"], color=BIXI_RED, linewidth=2.6, marker="o", markersize=5, label="Semaine (départs moy./station)")
    ax.plot(wkd["hour"], wkd["moy_departs"], color=BLUE_ACCENT, linewidth=2.6, marker="s", markersize=5, label="Fin de semaine (départs moy./station)")

    ax.fill_between(sem["hour"], sem["moy_departs"], alpha=0.08, color=BIXI_RED)
    ax.fill_between(wkd["hour"], wkd["moy_departs"], alpha=0.08, color=BLUE_ACCENT)

    ax.set_xticks(range(0, 24))
    ax.set_xlim(-0.3, 23.3)
    ax.set_xlabel("Heure de la journée")
    ax.set_ylabel("Départs moyens / station / heure")
    ax.yaxis.grid(True)

    # Annotations pics semaine
    if not sem.empty:
        peak_am = sem[sem["hour"].between(6, 11)].sort_values("moy_departs", ascending=False).iloc[0]
        peak_pm = sem[sem["hour"].between(15, 20)].sort_values("moy_departs", ascending=False).iloc[0]
        ax.annotate(
            f"Pic matin ({int(peak_am['hour'])}h)\n{peak_am['moy_departs']:.1f} vélos/h",
            xy=(peak_am["hour"], peak_am["moy_departs"]),
            xytext=(peak_am["hour"] - 2.2, peak_am["moy_departs"] + 0.9),
            arrowprops=dict(arrowstyle="->", color=BIXI_RED, lw=1.4),
            fontsize=9, fontweight="bold", color=BIXI_RED, ha="center",
        )
        ax.annotate(
            f"Pic soir ({int(peak_pm['hour'])}h)\n{peak_pm['moy_departs']:.1f} vélos/h",
            xy=(peak_pm["hour"], peak_pm["moy_departs"]),
            xytext=(peak_pm["hour"] + 1.5, peak_pm["moy_departs"] + 0.6),
            arrowprops=dict(arrowstyle="->", color=BIXI_RED, lw=1.4),
            fontsize=9, fontweight="bold", color=BIXI_RED, ha="center",
        )

    ax.legend(loc="upper left")
    style_title_subtitle(
        ax,
        "Profil horaire de la demande : pendulaire en semaine vs loisir le week-end",
        "Moyenne par station et par heure sur les 1,20 M d'observations (df_features.parquet)",
    )
    fig.tight_layout()
    return save_chart(fig, ASSETS_DIR / "10_vm_hourly_profile.png")


def export_11_timeseries_real_vs_pred(test_predictions) -> Path:
    """11 — Série chronologique Réel vs Prédit (16–22 juin 2026) sur la station #1."""
    top_station = (
        test_predictions.groupBy("station_name")
        .agg(F.sum("departures").alias("tot"))
        .orderBy(F.desc("tot"))
        .first()["station_name"]
    )

    ts_pd = (
        test_predictions.filter(
            (F.col("station_name") == top_station)
            & (F.col("hour_ts") >= F.lit("2026-06-16 00:00:00"))
            & (F.col("hour_ts") < F.lit("2026-06-23 00:00:00"))
        )
        .select("hour_ts", "departures", "pred_departures", "net_flow", "pred_net_flow")
        .orderBy("hour_ts")
        .toPandas()
    )
    ts_pd["hour_ts"] = pd.to_datetime(ts_pd["hour_ts"])

    fig, axes = plt.subplots(2, 1, figsize=(12.5, 6.4), sharex=True)

    axes[0].plot(ts_pd["hour_ts"], ts_pd["departures"], color=SLATE_DARK, linewidth=1.8, label="Départs réels")
    axes[0].plot(ts_pd["hour_ts"], ts_pd["pred_departures"], color=BIXI_RED, linewidth=2.0, linestyle="--", label="Départs prédits (GBT)")
    axes[0].set_ylabel("Départs / heure")
    axes[0].yaxis.grid(True)
    axes[0].legend(loc="upper right", ncol=2)
    axes[0].set_title(f"Départs horaires — Station phare : {top_station}", loc="left", fontsize=11.5)

    axes[1].plot(ts_pd["hour_ts"], ts_pd["net_flow"], color=TEAL_OK, linewidth=1.7, alpha=0.85, label="Flux net réel (Arrivées − Départs)")
    axes[1].plot(ts_pd["hour_ts"], ts_pd["pred_net_flow"], color=BIXI_RED, linewidth=1.9, linestyle="--", label="Flux net prédit")
    axes[1].axhline(0, color=SLATE_MUTED, linewidth=1.0)
    axes[1].axhline(5, color=BLUE_DARK, linestyle=":", linewidth=0.9, alpha=0.7)
    axes[1].axhline(-5, color=BIXI_RED, linestyle=":", linewidth=0.9, alpha=0.7)
    axes[1].set_ylabel("Flux net / heure")
    axes[1].set_xlabel("Date (16–22 juin 2026)")
    axes[1].yaxis.grid(True)
    axes[1].legend(loc="upper right", ncol=2)
    axes[1].set_title("Flux net horaire et seuils d'alerte (±5 vélos/h)", loc="left", fontsize=11.5)

    axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%d juin"))
    axes[1].xaxis.set_major_locator(mdates.DayLocator())

    style_title_subtitle(
        fig,
        "Suivi horaire hors-échantillon : le modèle capture les pics et le sens des déséquilibres",
        f"Station : {top_station} · Jeu de test du 16 au 22 juin 2026",
        y_title=1.03,
    )
    fig.tight_layout()
    return save_chart(fig, ASSETS_DIR / "11_vm_timeseries_real_vs_pred.png")


def export_12_feature_importance(pipeline_model: PipelineModel) -> Path:
    """12 — Top 10 des variables les plus influentes (GBTRegressor Départs vs Arrivées)."""
    assembler = pipeline_model.stages[3]
    dep_model = pipeline_model.stages[4]
    arr_model = pipeline_model.stages[5]

    feature_cols = assembler.getInputCols()
    imp_df = pd.DataFrame({
        "feature": feature_cols,
        "label": [FEATURE_LABELS_FR.get(c, c) for c in feature_cols],
        "imp_dep": dep_model.featureImportances.toArray(),
        "imp_arr": arr_model.featureImportances.toArray(),
    }).sort_values("imp_dep", ascending=True).tail(10)

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    y = np.arange(len(imp_df))
    h = 0.36

    b1 = ax.barh(y + h / 2, imp_df["imp_dep"] * 100, height=h, color=BIXI_RED, label="Modèle Départs")
    b2 = ax.barh(y - h / 2, imp_df["imp_arr"] * 100, height=h, color=BLUE_ACCENT, label="Modèle Arrivées")

    ax.set_yticks(y)
    ax.set_yticklabels(imp_df["label"], fontsize=10, fontweight="bold", color=SLATE_DARK)
    ax.set_xlabel("Importance relative (%)")
    ax.set_xlim(0, max(imp_df["imp_dep"].max(), imp_df["imp_arr"].max()) * 118)
    ax.xaxis.grid(True)

    for bar in b1:
        w = bar.get_width()
        ax.text(w + 0.4, bar.get_y() + bar.get_height() / 2, f"{w:.1f} %", va="center", ha="left", fontsize=8.8, fontweight="bold", color=SLATE_DARK)

    ax.legend(loc="lower right")
    style_title_subtitle(
        ax,
        "Top 10 des variables explicatives (GBTRegressor)",
        "L'inertie récente (lags 1h/24h), l'heure et la popularité de la station dominent la prédiction",
    )
    fig.tight_layout()
    return save_chart(fig, ASSETS_DIR / "12_vm_feature_importance.png")


def export_13_scatter_real_vs_pred(test_predictions) -> Path:
    """13 — Nuage de dispersion Départs réels vs prédits sur échantillon du jeu de test."""
    n_test = test_predictions.count()
    sample_pd = (
        test_predictions.select("departures", "pred_departures")
        .sample(withReplacement=False, fraction=min(1.0, 5000.0 / max(1, n_test)), seed=42)
        .limit(4000)
        .toPandas()
    )

    fig, ax = plt.subplots(figsize=(6.8, 5.6))
    ax.scatter(
        sample_pd["departures"],
        sample_pd["pred_departures"],
        color=BLUE_DARK,
        alpha=0.22,
        s=18,
        edgecolors="none",
        label="Observations test (échantillon)",
    )
    max_val = float(max(sample_pd["departures"].max(), sample_pd["pred_departures"].max()))
    ax.plot([0, max_val], [0, max_val], color=BIXI_RED, linestyle="--", linewidth=2.0, label="Prédiction parfaite (y = x)")

    ax.set_xlim(-1, max_val * 1.03)
    ax.set_ylim(-1, max_val * 1.03)
    ax.set_xlabel("Départs réels (vélos / h)")
    ax.set_ylabel("Départs prédits (vélos / h)")
    ax.grid(True)
    ax.legend(loc="upper left")

    style_title_subtitle(
        ax,
        "Calibration : Départs réels vs prédits",
        "Jeu de test hors-échantillon (16–28 juin 2026) · MAE = 2,07 vélos/h",
    )
    fig.tight_layout()
    return save_chart(fig, ASSETS_DIR / "13_vm_scatter_real_vs_pred.png")


def main() -> None:
    apply_bixi_theme()
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName("MTI850 - BIXI Export Visuels Canva")
        .config("spark.driver.memory", "4g")
        .config("spark.sql.shuffle.partitions", "16")
        .config("spark.sql.adaptive.enabled", "true")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")

    use_hdfs = is_hdfs_available()
    features_path = "hdfs://localhost:9000/user/mti850/bixi/df_features.parquet" if use_hdfs else "df_features.parquet"
    model_path = "hdfs://localhost:9000/user/mti850/bixi/models/bixi_rebalancing_pipeline" if use_hdfs else "models/bixi_rebalancing_pipeline"

    print(f"HDFS actif : {use_hdfs}")
    print(f"Lecture Parquet : {features_path}")
    print(f"Chargement PipelineModel : {model_path}")

    df_data = spark.read.parquet(features_path).drop(
        "station_idx", "arrondissement_idx", "station_freq_rank", "features"
    )
    pipeline_model = PipelineModel.load(model_path)

    test_df = df_data.filter(F.col("hour_ts") >= F.lit("2026-06-16 00:00:00"))
    test_predictions = (
        pipeline_model.transform(test_df)
        .withColumn("pred_departures", F.greatest(F.lit(0.0), F.col("pred_departures")))
        .withColumn("pred_arrivals", F.greatest(F.lit(0.0), F.col("pred_arrivals")))
        .withColumn("pred_net_flow", F.col("pred_arrivals") - F.col("pred_departures"))
        .cache()
    )

    exported = [
        export_10_hourly_profile(df_data),
        export_11_timeseries_real_vs_pred(test_predictions),
        export_12_feature_importance(pipeline_model),
        export_13_scatter_real_vs_pred(test_predictions),
    ]

    test_predictions.unpersist()
    spark.stop()

    print(f"Visuels VM exportés ({len(exported)}) dans {ASSETS_DIR} :")
    for p in exported:
        print(f"  - {p.name}")


if __name__ == "__main__":
    main()
