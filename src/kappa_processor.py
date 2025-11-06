"""
Procesador Kappa Simplificado - Sin Kafka
Procesa eventos en tiempo real usando cola en memoria
"""

import pandas as pd
import numpy as np
from datetime import datetime
from collections import defaultdict, deque
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import threading
import time

class KappaProcessor:
    """
    Procesador de eventos en tiempo real - Arquitectura Kappa
    Versión simplificada sin Kafka para ejecución directa
    """
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.tracks_df = None
        self.similarity_matrix = None
        self.user_interactions = defaultdict(list)
        self.track_popularity = defaultdict(int)
        self.event_queue = deque(maxlen=10000)
        
        self.audio_features = [
            'danceability', 'energy', 'key', 'loudness', 'mode',
            'speechiness', 'acousticness', 'instrumentalness',
            'liveness', 'valence', 'tempo'
        ]
        
        self.lock = threading.Lock()
        self.is_running = False
        self.processor_thread = None
        
    def load_data(self, csv_path):
        """Carga datos iniciales"""
        print("Cargando dataset...")
        df = pd.read_csv(csv_path)
        
        # Muestra representativa
        df_sample = df.groupby('track_genre', group_keys=False).apply(
            lambda x: x.sample(min(len(x), 50), random_state=42)
        ).reset_index(drop=True)
        
        self.tracks_df = df_sample
        
        # Preparar features
        features = self.tracks_df[self.audio_features].fillna(0)
        features_scaled = self.scaler.fit_transform(features)
        
        # Calcular similitud
        self.similarity_matrix = cosine_similarity(features_scaled)
        
        print(f"Dataset cargado: {len(self.tracks_df)} canciones")
        return True
        
    def start_processing(self):
        """Inicia el procesamiento de eventos en background"""
        if self.is_running:
            return
            
        self.is_running = True
        self.processor_thread = threading.Thread(target=self._process_events_loop, daemon=True)
        self.processor_thread.start()
        print("Procesador de eventos iniciado")
        
    def stop_processing(self):
        """Detiene el procesamiento"""
        self.is_running = False
        if self.processor_thread:
            self.processor_thread.join(timeout=2)
        print("Procesador detenido")
        
    def _process_events_loop(self):
        """Loop de procesamiento de eventos"""
        while self.is_running:
            if self.event_queue:
                with self.lock:
                    event = self.event_queue.popleft()
                    self._process_single_event(event)
            else:
                time.sleep(0.1)
                
    def add_event(self, user_id, track_id, interaction_type='play'):
        """Agrega un evento a la cola de procesamiento"""
        event = {
            'user_id': user_id,
            'track_id': track_id,
            'interaction_type': interaction_type,
            'timestamp': datetime.now().isoformat()
        }
        
        self.event_queue.append(event)
        
        # Procesar inmediatamente si no hay thread
        if not self.is_running:
            with self.lock:
                self._process_single_event(event)
        
        return event
        
    def _process_single_event(self, event):
        """Procesa un evento individual"""
        user_id = event['user_id']
        track_id = event['track_id']
        interaction_type = event['interaction_type']
        
        # Actualizar historial
        self.user_interactions[user_id].append(event)
        self.user_interactions[user_id] = self.user_interactions[user_id][-100:]
        
        # Actualizar popularidad
        weight = {'play': 1, 'like': 3, 'skip': -1}.get(interaction_type, 1)
        self.track_popularity[track_id] += weight
        
    def get_recommendations(self, track_id, user_id=None, top_n=10):
        """Genera recomendaciones en tiempo real"""
        with self.lock:
            track_idx = self.tracks_df[self.tracks_df['track_id'] == track_id].index
            
            if len(track_idx) == 0:
                return []
            
            track_idx = track_idx[0]
            
            # Similitudes base
            sim_scores = list(enumerate(self.similarity_matrix[track_idx]))
            sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
            sim_scores = sim_scores[1:top_n*2]
            
            # Aplicar boost de popularidad
            boosted_scores = []
            for idx, score in sim_scores:
                track = self.tracks_df.iloc[idx]
                popularity_boost = self.track_popularity.get(track['track_id'], 0) * 0.01
                final_score = score + popularity_boost
                boosted_scores.append((idx, final_score, track))
            
            # Personalización por usuario
            if user_id and user_id in self.user_interactions:
                user_history = self.user_interactions[user_id]
                liked_tracks = [i['track_id'] for i in user_history if i['type'] == 'like']
                
                if liked_tracks:
                    liked_genres = set()
                    for tid in liked_tracks:
                        track_row = self.tracks_df[self.tracks_df['track_id'] == tid]
                        if not track_row.empty:
                            liked_genres.add(track_row.iloc[0]['track_genre'])
                    
                    for i, (idx, score, track) in enumerate(boosted_scores):
                        if track['track_genre'] in liked_genres:
                            boosted_scores[i] = (idx, score * 1.2, track)
            
            # Top N final
            boosted_scores = sorted(boosted_scores, key=lambda x: x[1], reverse=True)
            boosted_scores = boosted_scores[:top_n]
            
            recommendations = []
            for idx, score, track in boosted_scores:
                recommendations.append({
                    'track_id': track['track_id'],
                    'track_name': track['track_name'],
                    'artists': track['artists'],
                    'track_genre': track['track_genre'],
                    'score': float(score),
                    'popularity': self.track_popularity.get(track['track_id'], 0)
                })
            
            return recommendations
    
    def get_user_profile(self, user_id):
        """Obtiene perfil de usuario"""
        with self.lock:
            if user_id not in self.user_interactions:
                return None
            
            interactions = self.user_interactions[user_id]
            
            liked = [i for i in interactions if i.get('interaction_type') == 'like']
            played = [i for i in interactions if i.get('interaction_type') == 'play']
            skipped = [i for i in interactions if i.get('interaction_type') == 'skip']
            
            return {
                'user_id': user_id,
                'total_interactions': len(interactions),
                'likes': len(liked),
                'plays': len(played),
                'skips': len(skipped),
                'recent_tracks': interactions[-5:]
            }
    
    def get_trending_tracks(self, top_n=10):
        """Obtiene trending tracks"""
        with self.lock:
            sorted_tracks = sorted(
                self.track_popularity.items(),
                key=lambda x: x[1],
                reverse=True
            )[:top_n]
            
            trending = []
            for track_id, popularity in sorted_tracks:
                track_row = self.tracks_df[self.tracks_df['track_id'] == track_id]
                if not track_row.empty:
                    track = track_row.iloc[0]
                    trending.append({
                        'track_id': track_id,
                        'track_name': track['track_name'],
                        'artists': track['artists'],
                        'track_genre': track['track_genre'],
                        'popularity': popularity
                    })
            
            return trending
    
    def get_stats(self):
        """Obtiene estadísticas del sistema"""
        with self.lock:
            total_interactions = sum(len(interactions) for interactions in self.user_interactions.values())
            
            return {
                'total_tracks': len(self.tracks_df),
                'total_users': len(self.user_interactions),
                'total_interactions': total_interactions,
                'events_in_queue': len(self.event_queue),
                'trending_count': len([p for p in self.track_popularity.values() if p > 0])
            }
