"""
Sistema de Recomendación de Música - Arquitectura Kappa
Aplicación Streamlit
"""

import streamlit as st
import pandas as pd
import sys
import os
import time
import random

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from kappa_processor import KappaProcessor

st.set_page_config(
    page_title="Recomendador Kappa - Tiempo Real",
    page_icon="⚡",
    layout="wide"
)

# Inicializar procesador
@st.cache_resource
def load_processor():
    processor = KappaProcessor()
    processor.load_data('data/dataset.csv')
    processor.start_processing()
    return processor

# Estado de sesión
if 'user_id' not in st.session_state:
    st.session_state.user_id = "usuario_demo"
if 'last_interaction' not in st.session_state:
    st.session_state.last_interaction = None

# Cargar procesador
processor = load_processor()

# Header
st.title("Sistema de Recomendación de Música")
st.markdown("**Arquitectura Kappa** - Procesamiento en Tiempo Real")

# Sidebar
with st.sidebar:
    st.header("Configuración")
    
    user_id = st.text_input("ID de Usuario", value=st.session_state.user_id)
    st.session_state.user_id = user_id
    
    st.divider()
    
    st.header("Estado del Sistema")
    stats = processor.get_stats()
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Canciones", f"{stats['total_tracks']:,}")
        st.metric("Usuarios", stats['total_users'])
    with col2:
        st.metric("Interacciones", stats['total_interactions'])
        st.metric("En Cola", stats['events_in_queue'])
    
    st.divider()
    
    # Perfil de usuario
    profile = processor.get_user_profile(user_id)
    if profile:
        st.subheader("Tu Actividad")
        st.write(f"▶ Plays: {profile['plays']}")
        st.write(f"❤ Likes: {profile['likes']}")
        st.write(f"⏭ Skips: {profile['skips']}")

# Tabs principales
tab1, tab2, tab3, tab4 = st.tabs([
    "Recomendaciones",
    "Arquitectura Kappa",
    "Trending en Tiempo Real",
    "Simulador de Eventos"
])

# TAB 1: Recomendaciones
with tab1:
    st.header("Obtener Recomendaciones")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        search_query = st.text_input(
            "Buscar canción",
            placeholder="Escribe el nombre de una canción..."
        )
        
        if search_query:
            matches = processor.tracks_df[
                processor.tracks_df['track_name'].str.contains(search_query, case=False, na=False)
            ].head(10)
            
            if not matches.empty:
                st.subheader("Resultados")
                
                selected_track = st.selectbox(
                    "Selecciona una canción:",
                    options=matches.index,
                    format_func=lambda x: f"{matches.loc[x, 'track_name']} - {matches.loc[x, 'artists']}"
                )
                
                if st.button("Obtener Recomendaciones", type="primary"):
                    track_info = matches.loc[selected_track]
                    
                    # Registrar interacción
                    processor.add_event(
                        user_id=st.session_state.user_id,
                        track_id=track_info['track_id'],
                        interaction_type='play'
                    )
                    
                    st.success(f"Reproduciendo: {track_info['track_name']}")
                    
                    # Obtener recomendaciones
                    recommendations = processor.get_recommendations(
                        track_id=track_info['track_id'],
                        user_id=st.session_state.user_id,
                        top_n=10
                    )
                    
                    st.subheader("Recomendaciones Personalizadas")
                    
                    for idx, rec in enumerate(recommendations, 1):
                        with st.container():
                            col_a, col_b, col_c, col_d = st.columns([3, 2, 1, 1])
                            
                            with col_a:
                                st.markdown(f"**{idx}. {rec['track_name']}**")
                                st.caption(f"{rec['artists']}")
                            
                            with col_b:
                                st.caption(f"Género: {rec['track_genre']}")
                            
                            with col_c:
                                st.metric("Score", f"{rec['score']:.2f}")
                            
                            with col_d:
                                if st.button("❤", key=f"like_{idx}"):
                                    processor.add_event(
                                        user_id=st.session_state.user_id,
                                        track_id=rec['track_id'],
                                        interaction_type='like'
                                    )
                                    st.success("Like registrado")
                                    time.sleep(0.5)
                                    st.rerun()
                            
                            st.divider()
            else:
                st.warning("No se encontraron canciones")
    
    with col2:
        st.info("""
        **Arquitectura Kappa**
        
        Procesamiento en tiempo real:
        - Cada interacción actualiza el modelo inmediatamente
        - Sin procesamiento batch separado
        - Recomendaciones siempre actualizadas
        """)

# TAB 2: Arquitectura Kappa
with tab2:
    st.header("Arquitectura Kappa - Procesamiento en Tiempo Real")
    
    st.markdown("""
    La Arquitectura Kappa simplifica el procesamiento de datos usando solo una capa de streaming en tiempo real.
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Arquitectura Lambda")
        st.code("""
Capa Batch (histórico)
    ↓
Capa de Velocidad (real-time)
    ↓
Capa de Servicio (fusión)
        """)
        st.caption("3 capas, mayor complejidad")
    
    with col2:
        st.subheader("Arquitectura Kappa")
        st.code("""
Stream de Eventos
    ↓
Procesador Único
    ↓
Modelo Actualizado
        """)
        st.caption("1 capa, más simple")
    
    st.divider()
    
    st.subheader("Flujo de Datos en Tiempo Real")
    
    st.markdown("""
    1. Usuario interactúa con canción (play, like, skip)
    2. Evento se agrega a la cola de procesamiento
    3. Procesador actualiza el modelo inmediatamente:
       - Historial de usuario
       - Popularidad de canciones
       - Preferencias personalizadas
    4. Próxima recomendación ya considera esta interacción
    """)
    
    st.subheader("Métricas del Sistema")
    
    stats = processor.get_stats()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Canciones", f"{stats['total_tracks']:,}")
    with col2:
        st.metric("Usuarios Activos", stats['total_users'])
    with col3:
        st.metric("Interacciones", stats['total_interactions'])
    with col4:
        st.metric("Eventos en Cola", stats['events_in_queue'])

# TAB 3: Trending
with tab3:
    st.header("Canciones Trending en Tiempo Real")
    
    st.markdown("Canciones más populares basadas en interacciones recientes")
    
    trending = processor.get_trending_tracks(top_n=20)
    
    if trending:
        for idx, track in enumerate(trending, 1):
            with st.container():
                col1, col2, col3, col4 = st.columns([1, 3, 2, 1])
                
                with col1:
                    st.markdown(f"**#{idx}**")
                
                with col2:
                    st.markdown(f"**{track['track_name']}**")
                    st.caption(track['artists'])
                
                with col3:
                    st.caption(f"Género: {track['track_genre']}")
                
                with col4:
                    st.metric("🔥", track['popularity'])
                
                st.divider()
    else:
        st.info("No hay datos de trending aún. Interactúa con canciones para generar trending.")

# TAB 4: Simulador
with tab4:
    st.header("Simulador de Actividad de Usuarios")
    
    st.markdown("Simula usuarios interactuando con canciones para ver el sistema en acción")
    
    col1, col2 = st.columns(2)
    
    with col1:
        num_events = st.slider("Número de eventos a simular", 5, 50, 20)
        
        if st.button("Simular Actividad", type="primary"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i in range(num_events):
                # Seleccionar usuario y canción aleatoria
                user = f"user_{random.randint(1, 10)}"
                track = processor.tracks_df.sample(1).iloc[0]
                interaction = random.choices(
                    ['play', 'like', 'skip'],
                    weights=[0.7, 0.2, 0.1]
                )[0]
                
                # Registrar evento
                processor.add_event(user, track['track_id'], interaction)
                
                # Actualizar progreso
                progress = (i + 1) / num_events
                progress_bar.progress(progress)
                status_text.text(f"Evento {i+1}/{num_events}: {user} - {interaction} - {track['track_name'][:30]}")
                
                time.sleep(0.1)
            
            st.success(f"{num_events} eventos simulados correctamente")
            time.sleep(1)
            st.rerun()
    
    with col2:
        st.info("""
        **Tipos de interacciones:**
        
        - ▶ **Play**: Reproducción (+1 popularidad)
        - ❤ **Like**: Me gusta (+3 popularidad)
        - ⏭ **Skip**: Saltar (-1 popularidad)
        
        Los eventos se procesan en tiempo real y actualizan el modelo inmediatamente.
        """)

# Footer
st.divider()
st.markdown("""
<div style="text-align: center; color: #888; padding: 1rem;">
    <p>Sistema de Recomendación de Música - Arquitectura Kappa</p>
    <p>Procesamiento en Tiempo Real | Dataset: Spotify</p>
</div>
""", unsafe_allow_html=True)
