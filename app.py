import streamlit as st
import pandas as pd
import plotly.express as px

# Configuración de página
st.set_page_config(page_title="Spotify Data Dashboard", page_icon="🎵", layout="wide")

# Caché de datos para no recargar el CSV pesado en cada interacción
@st.cache_data
def load_data():
    df = pd.read_csv("dataset.csv", index_col=0)
    # Pequeña limpieza de nulos en columnas críticas
    df = df.dropna(subset=['track_name', 'artists', 'track_genre'])
    return df

st.title("🎵 Spotify Metrics Dashboard")
st.markdown("""
Esta aplicación procesa datos locales (simulando la extracción mediante API) para obtener información relevante sobre las tendencias musicales.
A continuación se muestran 4 KPIs (Indicadores Clave de Rendimiento) que ofrecen información útil para tomar decisiones en plataformas digitales (e.g., curatoría de contenido, marketing o análisis de la competencia).
""")

# Carga de datos
with st.spinner("Cargando datos. Esto puede tardar unos segundos..."):
    df = load_data()

# Botón para descargar el dataset
csv = df.to_csv().encode('utf-8')
st.download_button(
    label="⬇️ Descargar Dataset / Playlist",
    data=csv,
    file_name='spotify_playlist.csv',
    mime='text/csv',
)

st.divider()

# ==========================================
# KPI 1: Top Artistas por Popularidad
# ==========================================
st.header("KPI 1: Top 10 Artistas Más Populares")
st.markdown("""
**Justificación**: Identificar a los artistas con mayor impacto sistemático es crucial para negociar licencias, lanzar campañas de marketing dirigidas o posicionarlos en las portadas de playlists premium. 
Filtrar a artistas con al menos 10 canciones publicadas asegura que descartamos *one-hit wonders* (éxitos de un solo día) y analizamos fidelidad recurrente.
""")

col1_1, col1_2 = st.columns([1, 2])

# Procesamiento de datos KPI 1
artist_stats = df.groupby('artists').agg({
    'popularity': 'mean',
    'track_name': 'count'
}).rename(columns={'track_name': 'track_count', 'popularity': 'avg_popularity'})

# Filtrar artistas con >10 temas y coger el top 10
top_artists = artist_stats[artist_stats['track_count'] >= 10].sort_values(by='avg_popularity', ascending=False).head(10).reset_index()

with col1_1:
    st.dataframe(top_artists.style.format({"avg_popularity": "{:.2f}"}), use_container_width=True)

with col1_2:
    fig1 = px.bar(
        top_artists, 
        x='artists', y='avg_popularity', 
        color='track_count', 
        labels={'artists': 'Artista', 'avg_popularity': 'Popularidad Promedio', 'track_count': 'Nº Canciones'},
        title="Promedio de Popularidad de Artistas Consolidados (Mín. 10 temas)"
    )
    st.plotly_chart(fig1, use_container_width=True)

st.info("**Conclusión**: Estos artistas garantizan reproducciones y retención de usuarios. Como plataforma o distribuidora, los recomendaríamos inmediatamente en la página principal y playlists de éxitos globales o locales.")

st.divider()

# ==========================================
# KPI 2: Distribución por Género (Top 15)
# ==========================================
st.header("KPI 2: Distribución del Catálogo por Género Musical")
st.markdown("""
**Justificación**: Para una plataforma de streaming es fundamental mantener un catálogo balanceado según los gustos globales. Un análisis de la densidad de pistas por género nos dice cuáles son los focos de contenido principales de nuestro repositorio, y cómo eso afecta a la popularidad global.
""")

col2_1, col2_2 = st.columns([1, 2])

genre_counts = df['track_genre'].value_counts().reset_index()
genre_counts.columns = ['track_genre', 'count']
genre_popularity = df.groupby('track_genre')['popularity'].mean().reset_index()

genre_stats = pd.merge(genre_counts, genre_popularity, on='track_genre').head(15)

with col2_1:
    st.dataframe(genre_stats.style.format({"popularity": "{:.2f}"}), use_container_width=True)

with col2_2:
    fig2 = px.pie(
        genre_stats, 
        names='track_genre', values='count', 
        color='popularity',
        title="Distribución de Contenido y Popularidad en el Top 15 de Géneros",
        hole=0.4
    )
    st.plotly_chart(fig2, use_container_width=True)

st.info("**Conclusión**: Un volumen alto de pistas en un género (slice grande en el donut) no siempre asegura que sea el más rentable. Las disqueras deben potenciar aquellos géneros cuyo color indique alta popularidad media, ya que generan mayor tracción.")

st.divider()

# ==========================================
# KPI 3: Relación Energía vs. Danzabilidad
# ==========================================
st.header("KPI 3: Comportamiento de los Éxitos (Energía vs. Danzabilidad)")
st.markdown("""
**Justificación**: Los algoritmos de recomendación (p.ej. el "Descubrimiento Semanal") se sirven de atributos acústicos para crear playlists contextuales. Si observamos una correlación en canciones de "Alta Popularidad", podemos automatizar la creación de playlists "Workout" o "Party" que sabemos que gustarán masivamente al público.
""")

col3_1, col3_2 = st.columns([1, 2])

# Filtramos canciones 'famosas' para no sobrecargar el gráfico (Popularidad > 85)
top_tracks = df[df['popularity'] > 85][['track_name', 'artists', 'energy', 'danceability', 'popularity']].drop_duplicates(subset=['track_name']).head(50)

with col3_1:
    st.dataframe(top_tracks, use_container_width=True)

with col3_2:
    fig3 = px.scatter(
        top_tracks, 
        x='danceability', y='energy', 
        size='popularity', color='popularity',
        hover_name='track_name', hover_data=['artists'],
        labels={'danceability': 'Danzabilidad', 'energy': 'Energía'},
        title="Correlación entre Energía y Danzabilidad en Hits Mundiales"
    )
    st.plotly_chart(fig3, use_container_width=True)

st.info("**Conclusión**: En base al agrupamiento en el gráfico, observamos si la tendencia de los grandes éxitos se sitúa hacia valores altos de ambas variables. Una plataforma usaría este insight para empujar en algoritmos canciones nuevas que tengan rangos parecidos de energía/danzabilidad, maximizando las posibilidades de un nuevo hit.")

st.divider()

# ==========================================
# KPI 4: Contenido Explícito vs No Explícito
# ==========================================
st.header("KPI 4: Rendimiento del Contenido Explícito")
st.markdown("""
**Justificación**: Con las regulaciones de mercado y control parental, muchas plataformas limitan la monetización del contenido explícito. Conocer si estas pistas son significativamente más populares o numerosas condiciona qué modelo publicitario implementar y qué contenido impulsar (por ejemplo, evitar contenido explícito en listas patrocinadas por ciertas marcas corporativas).
""")

col4_1, col4_2 = st.columns([1, 2])

explicit_stats = df.groupby('explicit').agg({
    'track_name': 'count',
    'popularity': 'mean'
}).reset_index()
explicit_stats['explicit'] = explicit_stats['explicit'].replace({True: 'Explícito', False: 'Limpio (Clean)'})
explicit_stats.columns = ['Restricción', 'Cantidad de Pistas', 'Popularidad Media']

with col4_1:
    st.dataframe(explicit_stats.style.format({"Popularidad Media": "{:.2f}"}), use_container_width=True)

with col4_2:
    # Usaremos barra para mejor comparativa de medias
    fig4 = px.bar(
        explicit_stats, 
        x='Restricción', y='Popularidad Media', 
        color='Cantidad de Pistas',
        text_auto='.2f',
        title="Diferencia de Popularidad entre temas Explícitos y Limpios"
    )
    st.plotly_chart(fig4, use_container_width=True)

st.info("**Conclusión**: Evaluar si el contenido explícito supera al limpio en popularidad permite tomar decisiones. Si un e-commerce fuera de música, los temas 'Limpios' podrían considerarse un producto 'Family Friendly'; saber cuál triunfa condiciona hacia donde va toda la inversión de adquisición de licencias.")
