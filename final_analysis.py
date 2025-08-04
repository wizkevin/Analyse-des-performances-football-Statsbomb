#!/usr/bin/env python3
"""
Analyse finale des performances football - Version complète et extensible
Le script charge les données de StatsBomb, extrait les performances des joueurs,
normalise les KPI, crée des données pour les radars charts et exporte le tout en CSV.
Idéal pour une intégration dans Power BI pour créer un dashboard complet.
Auteur : Kevin Doukpeni
Date : 2025
Version : 1.0
Utilisation : python final_analysis.py

Ce script est conçu pour être facilement extensible et modifiable.
Vous pouvez ajouter de nouvelles métriques, ajuster les agrégations ou modifier les exports CSV selon vos besoins.
Assurez-vous d'avoir les données de StatsBomb dans le format attendu avant d'exécuter ce script.
"""

import json
import pandas as pd
import numpy as np
import os
from tqdm import tqdm
import warnings
warnings.filterwarnings('ignore')

class FinalFootballAnalyzer:
    def __init__(self, data_path="statsbomb"):
        self.data_path = data_path
        self.competitions_df = None
        self.matches_df = None
        self.events_df = None
        self.players_performance_df = None
        
    def load_competitions(self):
        """Charge les données des compétitions"""
        print("Chargement des compétitions...")
        try:
            with open(f"{self.data_path}/competitions/competitions.json", 'r', encoding='utf-8') as f:
                competitions_data = json.load(f)
            
            self.competitions_df = pd.DataFrame(competitions_data)
            self.competitions_df['match_updated'] = pd.to_datetime(self.competitions_df['match_updated'], format='mixed', errors='coerce')
            self.competitions_df['match_available'] = pd.to_datetime(self.competitions_df['match_available'], format='mixed', errors='coerce')
            
            print(f" {len(self.competitions_df)} compétitions chargées")
            return self.competitions_df
        except Exception as e:
            print(f"Erreur lors du chargement des compétitions: {e}")
            return pd.DataFrame()
    
    def load_matches(self):
        """Charge les données des matchs disponibles"""
        print("Chargement des matchs...")
        matches_data = []
        
        try:
            # Parcourir tous les dossiers de compétitions
            for competition_folder in os.listdir(f"{self.data_path}/matches"):
                if os.path.isdir(f"{self.data_path}/matches/{competition_folder}"):
                    competition_id = int(competition_folder)
                    
                    # Parcourir tous les fichiers de matchs dans cette compétition
                    for match_file in os.listdir(f"{self.data_path}/matches/{competition_folder}"):
                        if match_file.endswith('.json'):
                            try:
                                with open(f"{self.data_path}/matches/{competition_folder}/{match_file}", 'r', encoding='utf-8') as f:
                                    match_data = json.load(f)
                                    
                                for match in match_data:
                                    match['competition_id'] = competition_id
                                    matches_data.append(match)
                            except Exception as e:
                                print(f" Erreur lors du chargement de {match_file}: {e}")
                                continue
            
            self.matches_df = pd.DataFrame(matches_data)
            
            if len(self.matches_df) > 0:
                # Nettoyer et formater les données
                self.matches_df['match_date'] = pd.to_datetime(self.matches_df['match_date'], errors='coerce')
                
                # Gérer les différents formats d'heure
                try:
                    self.matches_df['kick_off'] = pd.to_datetime(self.matches_df['kick_off'], format='%H:%M:%S.%f').dt.time
                except:
                    try:
                        self.matches_df['kick_off'] = pd.to_datetime(self.matches_df['kick_off'], format='%H:%M:%S').dt.time
                    except:
                        self.matches_df['kick_off'] = pd.to_datetime(self.matches_df['kick_off'], format='mixed', errors='coerce').dt.time
                
                # Extraire les informations des équipes
                self.matches_df['home_team_id'] = self.matches_df['home_team'].apply(lambda x: x.get('home_team_id') if isinstance(x, dict) else None)
                self.matches_df['home_team_name'] = self.matches_df['home_team'].apply(lambda x: x.get('home_team_name') if isinstance(x, dict) else None)
                self.matches_df['away_team_id'] = self.matches_df['away_team'].apply(lambda x: x.get('away_team_id') if isinstance(x, dict) else None)
                self.matches_df['away_team_name'] = self.matches_df['away_team'].apply(lambda x: x.get('away_team_name') if isinstance(x, dict) else None)
            
            print(f" {len(self.matches_df)} matchs chargés")
            return self.matches_df
            
        except Exception as e:
            print(f" Erreur lors du chargement des matchs: {e}")
            return pd.DataFrame()
    
    def load_events(self, max_files=None):
        """Charge les données des événements"""
        print("Chargement des événements...")
        events_data = []
        
        try:
            # Obtenir la liste des fichiers d'événements
            event_files = [f for f in os.listdir(f"{self.data_path}/events") if f.endswith('.json')]
            
            if max_files:
                event_files = event_files[:max_files]
            
            for event_file in tqdm(event_files, desc="Chargement des événements"):
                match_id = int(event_file.replace('.json', ''))
                
                try:
                    with open(f"{self.data_path}/events/{event_file}", 'r', encoding='utf-8') as f:
                        events = json.load(f)
                    
                    # Filtrer seulement les événements avec des joueurs
                    events_with_players = [event for event in events if 'player' in event and event['player'] is not None]
                    
                    for event in events_with_players:
                        event['match_id'] = match_id
                        events_data.append(event)
                        
                except Exception as e:
                    print(f" Erreur lors du chargement de {event_file}: {e}")
                    continue
            
            self.events_df = pd.DataFrame(events_data)
            # Ajout du genre de la compétition, la saison à chaque événement
            if self.events_df is not None and len(self.events_df) > 0 and self.matches_df is not None:
                match_gender_map = self.matches_df.set_index('match_id')['competition_id'].to_dict()
                comp_gender_map = self.competitions_df.set_index('competition_id')['competition_gender'].to_dict()
                comp_season_map = self.competitions_df.set_index('competition_id')['season_name'].to_dict()
                self.events_df['competition_id'] = self.events_df['match_id'].map(match_gender_map)
                self.events_df['competition_gender'] = self.events_df['competition_id'].map(comp_gender_map)
                self.events_df['season_name'] = self.events_df['competition_id'].map(comp_season_map)
            print(f" {len(self.events_df)} événements chargés")
            return self.events_df
            
        except Exception as e:
            print(f" Erreur lors du chargement des événements: {e}")
            return pd.DataFrame()
    
    def extract_player_performance_metrics(self):
        """Extrait les performances des joueurs à partir des événements réels"""
        print("Extraction des performances joueurs à partir des événements réels...")

        if self.events_df is None or len(self.events_df) == 0:
            print(" Aucun événement chargé")
            self.players_performance_df = pd.DataFrame()
            return self.players_performance_df

        # On ne garde que les événements avec un joueur et une équipe
        df = self.events_df
        df = df[df['player'].notnull() & df['team'].notnull()]

        # Extraire les infos de base
        df['player_id'] = df['player'].apply(lambda x: x.get('id') if isinstance(x, dict) else None)
        df['player_name'] = df['player'].apply(lambda x: x.get('name') if isinstance(x, dict) else None)
        df['team_id'] = df['team'].apply(lambda x: x.get('id') if isinstance(x, dict) else None)
        df['team_name'] = df['team'].apply(lambda x: x.get('name') if isinstance(x, dict) else None)

        # Pour la position, on prend la première position trouvée pour chaque joueur dans chaque match
        df['player_position'] = df['position'].apply(lambda x: x.get('name') if isinstance(x, dict) else None)

        # S'assurer que toutes les colonnes nécessaires existent
        for col in ['pass', 'shot', 'duel', 'foul_committed', 'foul_won', 'card']:
            if col not in df.columns:
                df[col] = None
        
        df['type_name'] = df['type'].apply(lambda x: x.get('name') if isinstance(x, dict) else x)
        # Agrégation par match et joueur
        agg = df.groupby(['match_id', 'player_id', 'player_name', 'player_position', 'team_id', 'team_name', 'competition_id', 'competition_gender','season_name']).agg(
            minutes_played=('minute', 'max'),
            passes_total=('type_name', lambda x: (x == 'Pass').sum()),
            passes_completed=('pass', lambda x: x.dropna().apply(lambda p: p.get('outcome') is None if isinstance(p, dict) else False).sum()),
            passes_key=('pass', lambda x: x.dropna().apply(lambda p: p.get('key_pass_id') is not None if isinstance(p, dict) else False).sum()),
            passes_long=('pass', lambda x: x.dropna().apply(lambda p: p.get('length', 0) > 30 if isinstance(p, dict) else False).sum()),
            shots_total=('type_name', lambda x: (x == 'Shot').sum()),
            shots_on_target=('shot', lambda x: x.dropna().apply(lambda s: s.get('outcome', {}).get('name') == 'Goal' or s.get('outcome', {}).get('name') == 'Saved' if isinstance(s, dict) else False).sum()),
            goals=('shot', lambda x: x.dropna().apply(lambda s: s.get('outcome', {}).get('name') == 'Goal' if isinstance(s, dict) else False).sum()),
            expected_goals=('shot', lambda x: x.dropna().apply(lambda s: s.get('statsbomb_xg', 0) if isinstance(s, dict) else 0).sum()),
            assists=('pass', lambda x: x.dropna().apply(lambda p: p.get('goal_assist', False) if isinstance(p, dict) else False).sum()),
            pressures_total=('type_name', lambda x: (x == 'Pressure').sum()),
            pressures_successful=('type_name', lambda x: 0),  # Pas dispo dans SB Open Data
            duels_total=('type_name', lambda x: (x == 'Duel').sum()),
            duels_won=('duel', lambda x: x.dropna().apply(lambda d: d.get('outcome', {}).get('name') == 'Won' if isinstance(d, dict) else False).sum()),
            duels_aerial=('duel', lambda x: x.dropna().apply(lambda d: d.get('type', {}).get('name') == 'Aerial' if isinstance(d, dict) else False).sum()),
            duels_aerial_won=('duel', lambda x: x.dropna().apply(lambda d: d.get('type', {}).get('name') == 'Aerial' and d.get('outcome', {}).get('name') == 'Won' if isinstance(d, dict) else False).sum()),
            tackles=('duel', lambda x: x.dropna().apply(lambda d: d.get('type', {}).get('name') == 'Tackle' if isinstance(d, dict) else False).sum()),
            interceptions=('type_name', lambda x: (x == 'Interception').sum()),
            clearances=('type_name', lambda x: (x == 'Clearance').sum()),
            fouls_committed=('foul_committed', 'count'),
            fouls_drawn=('foul_won', 'count'),
            yellow_cards=('card', lambda x: x.dropna().apply(lambda c: c.get('name') == 'Yellow Card' if isinstance(c, dict) else False).sum()),
            red_cards=('card', lambda x: x.dropna().apply(lambda c: c.get('name') == 'Red Card' if isinstance(c, dict) else False).sum())
        ).reset_index()

        # Nettoyage et valeurs manquantes
        agg['minutes_played'] = agg['minutes_played'].fillna(90)
        agg['expected_goals'] = agg['expected_goals'].fillna(0)

        # Calculs complémentaires
        agg['duels_ground'] = agg['duels_total'] - agg['duels_aerial']
        agg['duels_ground_won'] = agg['duels_won'] - agg['duels_aerial_won']

        # Pourcentages
        agg['pass_accuracy'] = (agg['passes_completed'] / agg['passes_total'].replace(0, 1)) * 100
        agg['pressure_intensity'] = 0  # Non dispo dans SB Open Data

        self.players_performance_df = agg
        print(f" {len(self.players_performance_df)} performances extraites")
        return self.players_performance_df
    
    def create_normalized_kpis(self):
        """Crée des KPI normalisés par 90 minutes"""
        print("Création des KPI normalisés...")
        
        if self.players_performance_df is None or len(self.players_performance_df) == 0:
            print(" Aucune donnée de performance à normaliser")
            return pd.DataFrame()
        
        # Copier le dataframe
        normalized_df = self.players_performance_df.copy()
        
        # Liste des métriques à normaliser
        metrics_to_normalize = [
            'passes_total', 'passes_completed', 'passes_key', 'passes_long',
            'pressures_total', 'pressures_successful',
            'duels_total', 'duels_won', 'duels_aerial', 'duels_aerial_won', 'duels_ground', 'duels_ground_won',
            'shots_total', 'shots_on_target', 'goals', 'expected_goals',
            'assists', 'interceptions', 'tackles', 'clearances', 'fouls_committed', 'fouls_drawn'
        ]
        
        # Normaliser par 90 minutes
        for metric in metrics_to_normalize:
            if metric in normalized_df.columns:
                normalized_df[f'{metric}_per_90'] = (normalized_df[metric] / normalized_df['minutes_played'].replace(0, 1)) * 90
        
        # Créer des métriques composites
        normalized_df['passes_completed_per_90'] = (normalized_df['passes_completed'] / normalized_df['minutes_played'].replace(0, 1)) * 90
        normalized_df['pass_accuracy_per_90'] = normalized_df['pass_accuracy']
        normalized_df['pressure_success_rate'] = normalized_df['pressure_intensity']
        normalized_df['duel_win_rate'] = (normalized_df['duels_won'] / normalized_df['duels_total'].replace(0, 1)) * 100
        normalized_df['aerial_duel_win_rate'] = (normalized_df['duels_aerial_won'] / normalized_df['duels_aerial'].replace(0, 1)) * 100
        normalized_df['ground_duel_win_rate'] = (normalized_df['duels_ground_won'] / normalized_df['duels_ground'].replace(0, 1)) * 100
        normalized_df['shot_accuracy'] = (normalized_df['shots_on_target'] / normalized_df['shots_total'].replace(0, 1)) * 100
        
        print(" KPI normalisés créés")
        return normalized_df
    
    def create_radar_chart_data(self):
        """Prépare les données pour les radars charts"""
        print("Préparation des données pour les radars charts...")
        
        # Sélectionner les métriques clés pour les radars
        radar_metrics = [
            'passes_completed_per_90', 'pass_accuracy_per_90', 'passes_key_per_90',
            'pressures_total_per_90', 'pressure_success_rate',
            'duels_won_per_90', 'duel_win_rate',
            'shots_total_per_90', 'shot_accuracy', 'expected_goals_per_90',
            'interceptions_per_90', 'tackles_per_90'
        ]
        
        # Calculer les percentiles pour chaque métrique
        radar_df = self.players_performance_df.copy()
        
        for metric in radar_metrics:
            if metric in radar_df.columns:
                radar_df[f'{metric}_percentile'] = radar_df[metric].rank(pct=True) * 100
        
        print(" Données pour radars charts préparées")
        return radar_df
    
    def export_to_csv(self, output_dir="output"):
        """Exporte tous les datasets en CSV"""
        print("Export des données en CSV...")
        
        # Créer le dossier de sortie
        os.makedirs(output_dir, exist_ok=True)
        
        # Exporter les datasets principaux
        if self.players_performance_df is not None and len(self.players_performance_df) > 0:
            self.players_performance_df.to_csv(f"{output_dir}/player_performance_detailed.csv", index=False)
            print(f" player_performance_detailed.csv exporté ({len(self.players_performance_df)} lignes)")
        
        # Créer et exporter les KPI normalisés
        normalized_df = self.create_normalized_kpis()
        if len(normalized_df) > 0:
            normalized_df.to_csv(f"{output_dir}/player_performance_normalized.csv", index=False)
            print(f" player_performance_normalized.csv exporté ({len(normalized_df)} lignes)")
        
        # Créer et exporter les données pour radars
        radar_df = self.create_radar_chart_data()
        if len(radar_df) > 0:
            radar_df.to_csv(f"{output_dir}/player_radar_data.csv", index=False)
            print(f" player_radar_data.csv exporté ({len(radar_df)} lignes)")
        
        # Créer et exporter le résumé par joueur
        if self.players_performance_df is not None and len(self.players_performance_df) > 0:
            player_summary = self.players_performance_df.groupby(['player_id', 'player_name', 'player_position', 'competition_gender']).agg({
                'match_id': 'nunique',
                'minutes_played': 'sum',
                'goals': 'sum',
                'assists': 'sum',
                'passes_total': 'sum',
                'passes_completed': 'sum',
                'passes_key': 'sum',
                'shots_total': 'sum',
                'shots_on_target': 'sum',
                'expected_goals': 'sum',
                'pressures_total': 'sum',
                'pressures_successful': 'sum',
                'duels_total': 'sum',
                'duels_won': 'sum',
                'tackles': 'sum',
                'interceptions': 'sum'
            }).reset_index()
            
            player_summary.columns = [
                'player_id', 'player_name', 'player_position', 'competition_gender', 'matches_played', 'total_minutes',
                'total_goals', 'total_assists', 'total_passes', 'total_passes_completed',
                'total_passes_key', 'total_shots', 'total_shots_on_target', 'total_xg',
                'total_pressures', 'total_pressures_successful', 'total_duels', 'total_duels_won',
                'total_tackles', 'total_interceptions'
            ]
            
            # Calculer les moyennes par 90 minutes
            player_summary['goals_per_90'] = (player_summary['total_goals'] / player_summary['total_minutes'].replace(0, 1)) * 90
            player_summary['assists_per_90'] = (player_summary['total_assists'] / player_summary['total_minutes'].replace(0, 1)) * 90
            player_summary['pass_accuracy'] = (player_summary['total_passes_completed'] / player_summary['total_passes'].replace(0, 1)) * 100
            player_summary['shot_accuracy'] = (player_summary['total_shots_on_target'] / player_summary['total_shots'].replace(0, 1)) * 100
            player_summary['pressure_success_rate'] = (player_summary['total_pressures_successful'] / player_summary['total_pressures'].replace(0, 1)) * 100
            player_summary['duel_win_rate'] = (player_summary['total_duels_won'] / player_summary['total_duels'].replace(0, 1)) * 100
            
            player_summary.to_csv(f"{output_dir}/player_summary.csv", index=False)
            print(f"player_summary.csv exporté ({len(player_summary)} lignes)")
        
        # Exporter les données de base
        if self.competitions_df is not None and len(self.competitions_df) > 0:
            self.competitions_df.to_csv(f"{output_dir}/competitions.csv", index=False)
            print(f"competitions.csv exporté ({len(self.competitions_df)} lignes)")
        
        if self.matches_df is not None and len(self.matches_df) > 0:
            self.matches_df.to_csv(f"{output_dir}/matches.csv", index=False)
            print(f"matches.csv exporté ({len(self.matches_df)} lignes)")
        
        print(f"\n Tous les fichiers CSV ont été exportés dans le dossier '{output_dir}'")
        print("Fichiers prêts à être importés dans Power BI pour créer le dashboard !")
    
    def run_analysis(self, max_event_files=None):
        """Exécute l'analyse complète"""
        print("Démarrage de l'analyse finale des performances football")
        print("=" * 60)
        
        # Charger toutes les données
        self.load_competitions()
        self.load_matches()
        
        self.load_events(max_files=max_event_files)
        self.extract_player_performance_metrics() 
        
        # Exporter en CSV
        self.export_to_csv()
        
        print("\n" + "=" * 60)
        print("Analyse terminée avec succès !")
        
        if self.players_performance_df is not None and len(self.players_performance_df) > 0:
            print("\n Statistiques :")
            print(f"   - Joueurs analysés : {self.players_performance_df['player_id'].nunique()}")
            print(f"   - Matchs analysés : {self.players_performance_df['match_id'].nunique()}")
            print(f"   - Total de passes : {self.players_performance_df['passes_total'].sum()}")
            print(f"   - Total de buts : {self.players_performance_df['goals'].sum()}")
            print(f"   - Total de tacles : {self.players_performance_df['tackles'].sum()}")
            
        else:
            print("\n  Aucune donnée de performance extraite")

def main():
    """Fonction principale"""
    analyzer = FinalFootballAnalyzer()
    
    # Démarrer l'analyse
    analyzer.run_analysis(max_event_files=1000)

if __name__ == "__main__":
    main() 