# Storyboard Canva — Demande et rééquilibrage du réseau BIXI à Montréal

**Durée totale cible :** 12 min 30 (+ 2 min 30 de marge / questions = 10–15 min)  
**Équipe 3 :** Laurine Fortin · Carole Beaugeois · Ethan Elfassi  
**Format Canva :** Présentation 16:9 (`1920 × 1080 px`), fond clair (`#FFFFFF` ou `#F8FAFC`).

---

## Guide rapide Canva (mise en page & charte BIXI)

- **Palette de couleurs à enregistrer dans Canva :**
  - Rouge BIXI (titres forts, accents, pénuries) : `#E31837`
  - Gris anthracite (texte principal) : `#1E293B`
  - Gris ardoise (sous-titres, légendes) : `#64748B`
  - Bleu ciel (arrivées, météo/pluie, surplus) : `#0EA5E9`
  - Vert émeraude (état OK, gains) : `#10B981`
- **Polices Canva recommandées :** *Montserrat Bold* (titres) + *Inter* ou *DM Sans* (corps et chiffres).
- **Règle d'or :** Maximum **3 à 4 lignes courtes par slide**. Les graphiques `presentation/assets/*.png` sont déjà en **300 DPI sur fond transparent** — il suffit de les glisser-déposer sans cadre supplémentaire.
- **Visuels issus de la VM :**
  - Lancez `python3 export_charts_vm.py` sur la VM (avec `chart_theme.py` dans le même dossier) pour obtenir les fichiers `10_vm_*.png` à `13_vm_*.png` avec la même charte transparente.
  - En secours immédiat (sans relancer la VM), les figures originales des notebooks sont déjà extraites dans `presentation/assets/raw_from_notebooks/`.

---

## Plan de passage (3 actes équilibrés)

| Acte | Orateur suggéré | Slides | Thème | Durée cible |
| :--- | :--- | :--- | :--- | :---: |
| **Acte 1** | Membre 1 (ex. Laurine) | Slides 1 à 5 | Contexte, Architecture Big Data & Insights EDA | **~4 min 00** |
| **Acte 2** | Membre 2 (ex. Carole) | Slides 6 à 9 | Feature Engineering, MLlib & Résultats Test | **~4 min 15** |
| **Acte 3** | Membre 3 (ex. Ethan) | Slides 10 à 13 | Structured Streaming, Alertes & Recommandations | **~4 min 15** |

---

## Détail slide par slide

### ACTE 1 — Contexte, Big Data & Insights EDA (~4 min)

#### Slide 1 — Titre (0:30)
- **Titre Canva :** Demande et rééquilibrage proactif du réseau BIXI à Montréal
- **Sous-titre :** MTI850 – Analytique des données massives (A26) | Équipe 3 : Laurine Fortin, Carole Beaugeois, Ethan Elfassi
- **Visuel :** Logo BIXI / photo vélo BIXI sobre ou bandeau rouge `#E31837`.
- **Notes orales :** Bonjour à tous. Aujourd'hui nous présentons notre solution Big Data pour anticiper la demande horaire aux stations BIXI à Montréal et déclencher des alertes de rééquilibrage en temps réel.

#### Slide 2 — Problématique & Objectif métier (0:45)
- **Titre Canva :** Passer d'un rééquilibrage réactif à une stratégie proactive
- **Contenu (3 cartes KPI / puces) :**
  - **Constat :** Aux heures de pointe, certaines stations se vident tandis que d'autres saturent.
  - **Objectif :** Prédire simultanément les **départs** et **arrivées horaires** par station (`flux_net = arrivées − départs`).
  - **Impact :** Moins de trajets de camions, baisse de l'empreinte carbone, meilleure disponibilité des vélos.
- **Visuel :** Icônes simples (Vélo / Camion / Horloge) ou schéma minimal `Station vide <-> Station pleine`.
- **Notes orales :** Le rééquilibrage est un défi logistique majeur pour BIXI : déplacer des vélos coûte cher et émet du CO₂. Notre objectif est de prédire à l'avance le flux net horaire de chaque station en croisant historique des trajets et météo locale.

#### Slide 3 — Architecture Big Data & Volumétrie (1:00)
- **Titre Canva :** Un pipeline distribué de 9,50 M de trajets jusqu'aux alertes live
- **Contenu :**
  - **Sources :** Trajets BIXI 2026 (`1,86 Go`, `9,50 M` lignes) + Pluviométrie Ville de Montréal.
  - **Traitement & Stockage :** Apache Spark + HDFS (`df_features.parquet`, `1,20 M` observations `station × heure`).
  - **Modélisation & Streaming :** Spark MLlib (`GBTRegressor` bi-cible) + Spark Structured Streaming.
- **Visuels :** `assets/01_pipeline_architecture.png` (en haut, pleine largeur) + `assets/02_funnel_volume_data.png` (en bas ou en encadré droite, ou scinder en 2 slides si vous préférez aérer).
- **Notes orales :** Pourquoi le Big Data ? À l'échelle d'une saison complète (~9,5 millions de trajets, 1,86 Go de CSV), les jointures horaires multi-sources et le calcul des fenêtres glissantes exigent Spark et HDFS. Après nettoyage, on conserve 98,15 % des trajets, agrégés en 1,20 million d'observations station × heure.

#### Slide 4 — Dynamique horaire & concentration spatiale (0:55)
- **Titre Canva :** Deux pics pendulaires et une forte polarisation sur le Plateau
- **Contenu :**
  - **Semaine vs Fin de semaine :** Double pic pendulaire (`8h` / `17h`) vs courbe de loisir l'après-midi.
  - **Polarisation :** Plateau-Mont-Royal (`1,57 M` dép.) et Ville-Marie (`1,08 M`) concentrent le déséquilibre (`|Δ| > 2,6/h`).
  - **Matin (7h–9h) :** `8` des `10` stations les plus déficitaires sont dans le Plateau (`−5,7` à `−6,8` vélos/h).
- **Visuels :** `assets/10_vm_hourly_profile.png` (gauche — ou `raw_from_notebooks/p1_cell18_fig1.png`) + `assets/04_stations_deficitaires_matin.png` (droite). *(Option : mentionner `03_top_arrondissements.png` en appui).*
- **Notes orales :** L'analyse exploratoire et nos requêtes Spark SQL révèlent deux signatures clés : d'abord une forte asymétrie temporelle entre la semaine et la fin de semaine ; ensuite un déséquilibre géographique marqué, avec 8 des 10 stations les plus déficitaires le matin situées sur le Plateau-Mont-Royal qui se vident vers le centre-ville.

#### Slide 5 — Effet météo : l'impact mesuré de la pluie (0:50)
- **Titre Canva :** La pluie réduit l'activité BIXI de ~25 % en journée
- **Contenu :**
  - **Départs moyens (7h–20h) :** `4,49` (sec) → `3,42` vélos/h sous la pluie (**−23,8 %**).
  - **Arrivées moyennes :** `4,11` → `2,99` vélos/h (**−27,3 %**).
  - **Déséquilibre moyen :** Recul de `2,42` à `2,01` vélos/h (**−16,9 %**).
- **Visuel :** `assets/05_impact_pluie.png` (centré, grande taille).
- **Notes orales :** En croisant les données de pluviométrie de la Ville de Montréal via Spark SQL sur plus de 900 000 observations diurnes, on observe une chute nette de 24 % à 27 % des trajets lorsqu'il pleut. C'est un signal essentiel que nous intégrons dans nos variables prédictives.

---

### ACTE 2 — Ingénierie des variables, Modélisation & Résultats (~4 min 15)

#### Slide 6 — Feature Engineering sans fuite de données (1:00)
- **Titre Canva :** 14 variables conçues pour prédire sans fuite du futur
- **Contenu :**
  - **Encodage malin :** `station_freq_rank` (rang continu issu de `StringIndexer`) + `arrondissement_idx` + GPS.
  - **Calendrier & Météo :** `hour`, `day_of_week`, `month`, `is_weekend`, `rain_mm`, `is_raining`.
  - **Inertie (Window lags) :** `lag_1h_departures`, `lag_1h_arrivals`, `lag_24h_departures`, `lag_1h_avg_duration_sec` *(en remplacement de la durée courante)*.
- **Visuel :** `assets/12_vm_feature_importance.png` *(ou schéma à 3 colonnes des 14 features + `assets/12_vm_feature_importance.png` sur la slide 9)*.
- **Notes orales :** Pour éviter toute fuite de données, nous avons exclu la durée moyenne de l'heure courante et utilisé son décalage d'une heure. De plus, convertir l'index de station en rang de popularité continu permet aux arbres de décision de capter l'achalandage de toutes les stations tout en gardant `maxBins=64` rapide en mémoire.

#### Slide 7 — Protocole d'évaluation chronologique (0:55)
- **Titre Canva :** Découpage chronologique strict & validation croisée temporelle
- **Contenu :**
  - **Zéro fuite temporelle :** Pas de `randomSplit` — découpage séquentiel `70,1 % / 15,2 % / 14,8 %`.
  - **Expanding-Window CV (2 plis) :** Entraînement croissant jusqu'au 15 mai puis 2 juin.
  - **Jeu de Test figé :** `16 → 28 juin 2026` (`176 880` observations jamais vues).
- **Visuel :** `assets/06_chronological_split_cv.png` (pleine largeur).
- **Notes orales :** Sur des séries temporelles, un découpage aléatoire fausse les résultats. Nous avons respecté l'ordre chronologique avec un jeu de test strictement isolé sur les deux dernières semaines de juin, et réglé nos hyperparamètres via une validation croisée à fenêtre croissante sur 100 % des données d'entraînement.

#### Slide 8 — Benchmark Spark MLlib & Optimisation (1:10)
- **Titre Canva :** `GBTRegressor` surclasse la régression linéaire sur les deux cibles
- **Contenu :**
  - **Benchmark Validation :** `GBTRegressor` réduit la RMSE de **6,6 %** vs `LinearRegression` (`R² = 0,573` vs `0,511`).
  - **Tuning (`ParamGridBuilder`) :** `4` configurations × `2` plis chronologiques (`maxDepth=7, maxIter=25` retenu à `RMSE = 3,2750`).
  - **Architecture :** Un `PipelineModel` unique prédit simultanément `pred_departures` et `pred_arrivals`.
- **Visuel :** `assets/07_model_comparison_val.png` (pleine largeur).
- **Notes orales :** La relation entre l'heure, la fin de semaine, la pluie et la station est fortement non linéaire. Sans surprise, Random Forest et surtout Gradient-Boosted Trees battent nettement la régression linéaire. Le réglage par grille confirme la configuration `maxDepth=7, maxIter=25` comme la plus performante.

#### Slide 9 — Évaluation finale sur le jeu de Test (1:10)
- **Titre Canva :** Une erreur moyenne de ~2,1 vélos/h hors-échantillon (R² ≈ 0,59)
- **Contenu (3 cartes KPI en haut) :**
  - **Départs :** `MAE = 2,07` | `RMSE = 3,25` | `R² = 0,587`
  - **Arrivées :** `MAE = 2,21` | `RMSE = 3,52` | `R² = 0,588`
  - **Flux net :** `MAE = 2,46` | `RMSE = 3,97` *(variance cumulée des 2 prédictions)*
- **Visuels :** `assets/08_cv_grid_heatmap_test.png` et/ou `assets/11_vm_timeseries_real_vs_pred.png` *(backup : `raw_from_notebooks/p2_cell25_fig1.png`)*.
- **Notes orales :** Sur les deux semaines de test inédites, notre modèle atteint une erreur moyenne de 2,07 vélos par heure sur les départs et 2,21 sur les arrivées. Sur le suivi temporel d'une station phare, on voit que le modèle reproduit fidèlement les pics matin/soir et le sens des déséquilibres.

---

### ACTE 3 — Déploiement Streaming, Alertes & Recommandations (~4 min 15)

#### Slide 10 — Architecture Spark Structured Streaming (1:00)
- **Titre Canva :** De l'entraînement batch au scoring en temps réel
- **Contenu :**
  - **Rechargement :** `PipelineModel.load()` depuis HDFS (`bixi_rebalancing_pipeline`).
  - **Flux continu :** `spark.readStream` surveille l'arrivée des micro-batchs horaires CSV.
  - **Règle d'alerte métier :**
    - `pred_net_flow <= −5` → **ALERTE PÉNURIE** *(Ajouter vélos)*
    - `pred_net_flow >= +5` → **ALERTE SURPLUS** *(Retirer vélos)*
- **Visuel :** Schéma simple à 3 étapes (Micro-batch CSV → `PipelineModel` → Table d'alertes `±5 vélos/h`) construit directement avec les formes Canva.
- **Notes orales :** Pour rendre le modèle opérationnel, nous avons déployé le pipeline sauvegardé dans Spark Structured Streaming. À chaque nouvelle tranche horaire reçue, le flux prédit départs et arrivées et lève automatiquement une alerte dès que le déséquilibre prévu atteint ±5 vélos par heure.

#### Slide 11 — Résultats de simulation en pointe du soir (1:15)
- **Titre Canva :** Simulation 16h–18h : 167 alertes actionnables sur 2 577 événements
- **Contenu :**
  - **Scénario :** 3 créneaux consécutifs du `16 juin 2026` (`856`, `877` et `844` stations actives).
  - **Filtrage efficace :** `93,5 %` des stations sont `OK` — seules **6,5 %** déclenchent une alerte (`116` pénuries, `51` surplus).
  - **Ciblage pertinent :** Square-Victoria (`−27,1` prédit / `−41` réel), Robert-Bourassa/Ste-Catherine (`−20,5` / `−40`), Charles-Biddle/Atwater (`+14,1` / `+13`).
- **Visuel :** `assets/09_streaming_alerts_summary.png` (pleine largeur).
- **Notes orales :** En rejouant la pointe du soir du 16 juin (16h, 17h et 18h), le système traite plus de 2 500 événements station-heure et isole les 167 situations critiques. Au lieu de surveiller 850+ stations manuellement, les équipes terrain savent exactement où envoyer les camions en priorité.

#### Slide 12 — Recommandations opérationnelles pour BIXI (1:00)
- **Titre Canva :** Comment exploiter ces prédictions sur le terrain ?
- **Contenu :**
  - **1. Tournées matinales ciblées (6h–7h) :** Pré-remplir les stations résidentielles du Plateau et Rosemont avant le pic de `8h`.
  - **2. Transferts inter-arrondissements le soir :** Redistribuer du centre-ville (Square-Victoria, Ste-Catherine) vers les zones de retour.
  - **3. Modulation météo dynamique :** Réduire les tournées préventives les jours de pluie (`−25 %` de demande, `−17 %` de déséquilibre).
- **Visuel :** `assets/03_top_arrondissements.png` (en support à droite) ou 3 blocs d'action Canva.
- **Notes orales :** Concrètement, ces résultats permettent trois actions immédiates pour BIXI : anticiper le déficit matinal du Plateau avant 7h, prioriser les stations de bureaux le soir dès 16h, et ajuster dynamiquement la flotte de camions selon la météo prévue.

#### Slide 13 — Limites, Perspectives & Conclusion (1:00)
- **Titre Canva :** Bilan du projet & pistes d'amélioration
- **Contenu :**
  - **Acquis :** Pipeline Big Data complet (9,50 M trajets → HDFS → GBT `MAE ~2,1` → Streaming live).
  - **Limites actuelles :** Pas d'état temps réel des bornes (vélos/ancrages disponibles via GBFS) ni de température/vent.
  - **Perspectives :** Ingestion du flux temps réel **GBFS BIXI** + Kafka, intégration des événements urbains et capacité des stations.
- **Visuel :** Frise de conclusion propre + « Merci ! Questions ? ».
- **Notes orales :** En conclusion, nous avons livré un pipeline Spark de bout en bout, sans fuite de données, avec une MAE d'environ 2 vélos/heure et un moteur d'alertes streaming fonctionnel. À terme, connecter le flux officiel GBFS de BIXI sur l'état réel des bornes permettrait d'affiner encore la précision des tournées. Merci pour votre attention, place aux questions !
