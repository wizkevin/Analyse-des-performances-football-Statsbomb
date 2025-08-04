# 📊 Analyse des Performances Football - StatsBomb

## 🎯 Objectif

Ce projet analyse les performances des joueurs de football en utilisant les données StatsBomb pour créer des datasets optimisés pour un outil de visualisation(Ex. Power BI). L'analyse couvre tous les aspects demandés : passes, pressions, duels, tirs, buts, xG, et comparaisons multijoueurs.

## 📁 Structure des Données

```
statsbomb/
├── competitions/
│   └── competitions.json          # Informations sur les compétitions
├── matches/
│   ├── 11/                        # competition_id = 11 (La Liga)
│   ├── 12/                        # competition_id = 12
│   ├── 2/                         # competition_id = 2
│   ├── 7/                         # competition_id = 7
│   └── 9/                         # competition_id = 9 (Bundesliga)
│   └── ...                        
└── events/
    ├── 9880.json                  # match_id = 9880
    ├── 9912.json                  # match_id = 9912
    └── ...                        # +3000 fichiers d'événements
```

## 🚀 Installation et Utilisation

### 1. Installation des dépendances

#### Créer un environnement et l'activer
python -m venv nom_de_environnement
cd nom_de_environnement
source /bin/activate  (Mac)

Scripts/activate  (Windows)


```bash
pip install -r requirements.txt
```

### 2. Exécution de l'analyse complète

```bash
python final_analysis.py
```

## 📊 Datasets Créés

### 1. `player_performance_detailed.csv`
**Données détaillées par match/joueur**

**Colonnes principales :**
- `match_id`, `player_id`, `player_name`
- `competition_id`, `competition_name`, `season_name`
- `match_date`, `home_team_name`, `away_team_name`, `team_name`
- `minutes_played`

**Métriques de performance :**
- **Passes :** `passes_total`, `passes_completed`, `passes_key`, `passes_long`, `pass_accuracy`
- **Pressions :** `pressures_total`, `pressures_successful`, `pressure_intensity`
- **Duels :** `duels_total`, `duels_won`, `duels_aerial`, `duels_aerial_won`, `duels_ground`, `duels_ground_won`
- **Tirs/Buts :** `shots_total`, `shots_on_target`, `goals`, `expected_goals`
- **Autres :** `assists`, `interceptions`, `tackles`, `clearances`, `fouls_committed`, `fouls_drawn`, `yellow_cards`, `red_cards`

### 2. `player_performance_normalized.csv`
**KPI normalisés par 90 minutes**

**Métriques normalisées :**
- `passes_total_per_90`, `passes_completed_per_90`, `passes_key_per_90`, `passes_long_per_90`
- `pressures_total_per_90`, `pressures_successful_per_90`
- `duels_total_per_90`, `duels_won_per_90`, `duels_aerial_per_90`, `duels_aerial_won_per_90`
- `shots_total_per_90`, `shots_on_target_per_90`, `goals_per_90`, `expected_goals_per_90`
- `assists_per_90`, `interceptions_per_90`, `tackles_per_90`, `clearances_per_90`

**Métriques composites :**
- `pass_accuracy_per_90`, `pressure_success_rate`, `duel_win_rate`
- `aerial_duel_win_rate`, `ground_duel_win_rate`, `shot_accuracy`

### 3. `player_radar_data.csv`
**Données pour radars charts**

**Métriques pour radars :**
- `passes_completed_per_90_percentile`
- `pass_accuracy_per_90_percentile`
- `passes_key_per_90_percentile`
- `pressures_total_per_90_percentile`
- `pressure_success_rate_percentile`
- `duels_won_per_90_percentile`
- `duel_win_rate_percentile`
- `shots_total_per_90_percentile`
- `shot_accuracy_percentile`
- `expected_goals_per_90_percentile`
- `interceptions_per_90_percentile`
- `tackles_per_90_percentile`

### 4. `player_summary.csv`
**Résumé par joueur (agrégé sur tous les matchs)**

**Métriques agrégées :**
- `matches_played`, `total_minutes`
- `goals_per_90`, `assists_per_90`
- `pass_accuracy`, `shot_accuracy`
- `pressure_success_rate`, `duel_win_rate`

### 5. `competitions.csv` et `matches.csv`
**Données de référence**

## 📈 Analyses et Réalisation de dashboard et graphique Power BI

### 1. Dashboard Principal - Vue d'Ensemble


![Dashboard](assets/Dashboard-analyse-performances-joueurs-foot.PNG)


## 📞 Support

Pour toute question ou problème, vérifiez d'abord :
1. Que toutes les dépendances sont installées
2. Que les données StatsBomb sont dans le bon format
3. Que les permissions de fichiers sont correctes

---

**NB :** Cette version du code est amenée à évoluer dans le temps, le dashboard Power BI également.


**🎯 Objectif final :** Créer un dashboard Power BI complet et interactif permettant d'analyser les performances des joueurs de football de manière approfondie et professionnelle. 