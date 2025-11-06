#!/bin/bash

# Script de inicio para Sistema Kappa con Streamlit
# Para ejecutar en servidor Ubuntu

echo "=== Sistema de Recomendación - Arquitectura Kappa ==="
echo ""

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 no está instalado"
    exit 1
fi

# Instalar dependencias
echo "Instalando dependencias..."
pip3 install -r requirements.txt

echo ""
echo "=== Iniciando aplicación Streamlit ==="
echo ""
echo "La aplicación estará disponible en:"
echo "  - Local: http://localhost:8501"
echo "  - Red: http://$(hostname -I | awk '{print $1}'):8501"
echo ""
echo "Presiona Ctrl+C para detener"
echo ""

# Iniciar Streamlit
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
