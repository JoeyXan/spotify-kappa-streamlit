# Sistema de Recomendación de Música - Arquitectura Kappa

Sistema de recomendación en tiempo real con interfaz Streamlit, basado en Arquitectura Kappa.

## Arquitectura Kappa

A diferencia de Lambda que tiene 3 capas (Batch + Velocidad + Servicio), Kappa usa una sola capa de procesamiento en tiempo real.

```
Eventos de Usuario → Cola de Procesamiento → Modelo Actualizado → Recomendaciones
```

### Ventajas

- Arquitectura más simple
- Todo el procesamiento es en tiempo real
- Modelo siempre actualizado
- Menor complejidad operacional

## Instalación en Servidor Ubuntu

### Requisitos

- Ubuntu 20.04+
- Python 3.8+
- 4 GB RAM mínimo
- Puerto 8501 disponible

### Paso 1: Copiar archivos al servidor

```bash
# Desde tu máquina local
scp spotify-kappa-streamlit.tar.gz usuario@tu-servidor:/home/usuario/

# En el servidor
cd /home/usuario
tar -xzf spotify-kappa-streamlit.tar.gz
cd spotify-kappa-streamlit
```

### Paso 2: Ejecutar

```bash
./start.sh
```

La aplicación estará disponible en:
- Local: http://localhost:8501
- Red: http://IP-DE-TU-SERVIDOR:8501

## Uso

### 1. Buscar y Recomendar

1. Busca una canción en la pestaña "Recomendaciones"
2. Selecciona una canción
3. Haz clic en "Obtener Recomendaciones"
4. El sistema te mostrará 10 canciones similares

### 2. Interactuar

- Cada búsqueda registra un "play"
- Puedes dar "like" a las recomendaciones
- Todas las interacciones actualizan el modelo en tiempo real

### 3. Ver Trending

- Pestaña "Trending en Tiempo Real"
- Muestra las canciones más populares
- Se actualiza con cada interacción

### 4. Simular Actividad

- Pestaña "Simulador de Eventos"
- Genera eventos aleatorios de usuarios
- Útil para probar el sistema

## Arquitectura Técnica

### Componentes

1. **KappaProcessor**: Procesador de eventos en tiempo real
   - Cola de eventos en memoria (deque)
   - Thread de procesamiento en background
   - Actualización inmediata del modelo

2. **Streamlit App**: Interfaz de usuario
   - 4 pestañas principales
   - Visualización en tiempo real
   - Interacción con el procesador

3. **Modelo de Recomendación**:
   - Similitud coseno entre características de audio
   - Boost de popularidad en tiempo real
   - Personalización por usuario

### Flujo de Datos

```
1. Usuario busca canción
   ↓
2. Evento se agrega a la cola
   ↓
3. Thread procesa evento:
   - Actualiza historial de usuario
   - Actualiza popularidad de canción
   ↓
4. Modelo actualizado inmediatamente
   ↓
5. Próxima recomendación considera este evento
```

## Diferencias con Arquitectura Lambda

| Aspecto | Lambda | Kappa |
|---------|--------|-------|
| Capas | 3 (Batch+Velocidad+Servicio) | 1 (Stream) |
| Complejidad | Alta | Media |
| Latencia | Media | Baja |
| Procesamiento | Batch + Real-time | Solo Real-time |
| Mantenimiento | Complejo | Simple |

## Estructura del Proyecto

```
spotify-kappa-streamlit/
├── src/
│   └── kappa_processor.py    # Procesador de eventos
├── data/
│   └── dataset.csv           # Dataset de Spotify
├── app.py                    # Aplicación Streamlit
├── requirements.txt          # Dependencias
├── start.sh                  # Script de inicio
└── README.md                 # Este archivo
```

## Dataset

- Fuente: Spotify Tracks Dataset
- 114,000 canciones
- 125 géneros musicales
- 11 características de audio por canción

## Características de Audio

- danceability: Qué tan bailable es
- energy: Intensidad y actividad
- valence: Positividad musical
- acousticness: Nivel acústico
- instrumentalness: Contenido instrumental
- speechiness: Presencia de voz hablada
- liveness: Grabación en vivo
- tempo: Velocidad (BPM)
- loudness: Volumen (dB)
- key: Tonalidad
- mode: Mayor/menor

## Configuración Avanzada

### Cambiar puerto

Edita `start.sh` y cambia `8501` por el puerto deseado.

### Permitir acceso externo

```bash
# Abrir puerto en firewall
sudo ufw allow 8501/tcp
sudo ufw reload
```

### Ejecutar en background

```bash
# Con nohup
nohup ./start.sh &

# O con screen
screen -S kappa
./start.sh
# Presiona Ctrl+A, luego D para desconectar
```

## Troubleshooting

### Error: "Port already in use"

```bash
# Matar proceso en puerto 8501
sudo lsof -ti:8501 | xargs kill -9
```

### Error: "Module not found"

```bash
# Reinstalar dependencias
pip3 install -r requirements.txt
```

### Aplicación lenta

Reduce el tamaño del dataset editando `src/kappa_processor.py`:

```python
# Línea 43, cambiar 50 por 30
lambda x: x.sample(min(len(x), 30), random_state=42)
```

## Comandos Útiles

```bash
# Iniciar aplicación
./start.sh

# Ver procesos de Streamlit
ps aux | grep streamlit

# Detener aplicación
pkill -f streamlit

# Ver logs
tail -f ~/.streamlit/logs/streamlit.log
```

## Licencia

Dataset bajo licencia ODbL-1.0 (Open Database License).
