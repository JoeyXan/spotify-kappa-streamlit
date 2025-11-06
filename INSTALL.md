# Guía de Instalación en Servidor Ubuntu

Esta guía te ayudará a instalar y ejecutar el sistema en tu servidor Ubuntu paso a paso.

## Requisitos del Servidor

- Ubuntu 20.04 LTS o superior
- Python 3.8 o superior
- 4 GB RAM mínimo
- 5 GB espacio en disco
- Acceso root o sudo

## Instalación Paso a Paso

### Paso 1: Actualizar el sistema

```bash
sudo apt-get update
sudo apt-get upgrade -y
```

### Paso 2: Instalar Python y pip

```bash
# Instalar Python 3 y pip
sudo apt-get install -y python3 python3-pip

# Verificar instalación
python3 --version
pip3 --version
```

### Paso 3: Copiar archivos al servidor

Opción A - Desde tu máquina local:
```bash
scp spotify-kappa-streamlit.tar.gz usuario@tu-servidor:/home/usuario/
```

Opción B - Descargar directamente en el servidor:
```bash
# Si tienes el archivo en algún servidor web
wget http://tu-servidor/spotify-kappa-streamlit.tar.gz
```

### Paso 4: Extraer archivos

```bash
cd /home/usuario
tar -xzf spotify-kappa-streamlit.tar.gz
cd spotify-kappa-streamlit
```

### Paso 5: Instalar dependencias

```bash
pip3 install -r requirements.txt
```

Si tienes problemas de permisos:
```bash
pip3 install --user -r requirements.txt
```

### Paso 6: Verificar archivos

```bash
ls -la
```

Deberías ver:
```
app.py
start.sh
requirements.txt
README.md
src/
data/
```

### Paso 7: Dar permisos de ejecución

```bash
chmod +x start.sh
```

### Paso 8: Ejecutar la aplicación

```bash
./start.sh
```

Verás algo como:
```
=== Sistema de Recomendación - Arquitectura Kappa ===

Instalando dependencias...
...

=== Iniciando aplicación Streamlit ===

La aplicación estará disponible en:
  - Local: http://localhost:8501
  - Red: http://192.168.1.100:8501

Presiona Ctrl+C para detener

  You can now view your Streamlit app in your browser.
```

### Paso 9: Abrir en el navegador

Desde tu máquina local, abre:
```
http://IP-DE-TU-SERVIDOR:8501
```

## Configuración de Firewall

Si no puedes acceder desde fuera del servidor:

```bash
# Permitir puerto 8501
sudo ufw allow 8501/tcp

# Verificar reglas
sudo ufw status

# Si el firewall está inactivo, activarlo
sudo ufw enable
```

## Ejecutar en Background

### Opción 1: Con nohup

```bash
nohup ./start.sh > kappa.log 2>&1 &

# Ver el proceso
ps aux | grep streamlit

# Ver logs
tail -f kappa.log

# Detener
pkill -f streamlit
```

### Opción 2: Con screen

```bash
# Instalar screen
sudo apt-get install -y screen

# Crear sesión
screen -S kappa

# Ejecutar aplicación
./start.sh

# Desconectar (Ctrl+A, luego D)

# Reconectar
screen -r kappa

# Listar sesiones
screen -ls
```

### Opción 3: Como servicio systemd

```bash
# Crear archivo de servicio
sudo nano /etc/systemd/system/kappa-streamlit.service
```

Contenido:
```ini
[Unit]
Description=Kappa Streamlit App
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/spotify-kappa-streamlit
ExecStart=/usr/bin/python3 -m streamlit run app.py --server.port 8501 --server.address 0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# Habilitar e iniciar servicio
sudo systemctl daemon-reload
sudo systemctl enable kappa-streamlit
sudo systemctl start kappa-streamlit

# Verificar estado
sudo systemctl status kappa-streamlit

# Ver logs
sudo journalctl -u kappa-streamlit -f

# Detener
sudo systemctl stop kappa-streamlit
```

## Acceso Remoto Seguro

### Opción 1: Túnel SSH

Desde tu máquina local:
```bash
ssh -L 8501:localhost:8501 usuario@tu-servidor
```

Luego abre en tu navegador local:
```
http://localhost:8501
```

### Opción 2: Nginx como proxy inverso

```bash
# Instalar Nginx
sudo apt-get install -y nginx

# Crear configuración
sudo nano /etc/nginx/sites-available/kappa
```

Contenido:
```nginx
server {
    listen 80;
    server_name tu-dominio.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# Habilitar sitio
sudo ln -s /etc/nginx/sites-available/kappa /etc/nginx/sites-enabled/

# Verificar configuración
sudo nginx -t

# Recargar Nginx
sudo systemctl reload nginx
```

Ahora puedes acceder en:
```
http://tu-dominio.com
```

## Verificación de Instalación

### Test 1: Verificar que Streamlit está corriendo

```bash
curl http://localhost:8501
```

Deberías ver HTML de la aplicación.

### Test 2: Verificar puerto

```bash
sudo netstat -tulpn | grep 8501
```

Deberías ver:
```
tcp  0  0  0.0.0.0:8501  0.0.0.0:*  LISTEN  12345/python3
```

### Test 3: Verificar logs

```bash
tail -f ~/.streamlit/logs/streamlit.log
```

No deberías ver errores.

## Troubleshooting

### Error: "Address already in use"

```bash
# Matar proceso en puerto 8501
sudo lsof -ti:8501 | xargs kill -9

# Reintentar
./start.sh
```

### Error: "ModuleNotFoundError"

```bash
# Reinstalar dependencias
pip3 install --upgrade -r requirements.txt
```

### Error: "Permission denied"

```bash
# Dar permisos al script
chmod +x start.sh

# O ejecutar con python directamente
python3 -m streamlit run app.py
```

### Aplicación muy lenta

```bash
# Verificar memoria
free -h

# Verificar CPU
top

# Si falta memoria, reducir el dataset
nano src/kappa_processor.py
# Cambiar línea 43: min(len(x), 50) → min(len(x), 30)
```

### No puedo acceder desde fuera

```bash
# Verificar firewall
sudo ufw status

# Permitir puerto
sudo ufw allow 8501/tcp

# Verificar que Streamlit escucha en 0.0.0.0
netstat -tulpn | grep 8501
```

## Actualización

Para actualizar la aplicación:

```bash
# Detener aplicación
pkill -f streamlit

# Actualizar archivos
cd ~/spotify-kappa-streamlit
# Copiar nuevos archivos aquí

# Reinstalar dependencias
pip3 install -r requirements.txt

# Reiniciar
./start.sh
```

## Desinstalación

```bash
# Detener aplicación
pkill -f streamlit

# Si usas systemd
sudo systemctl stop kappa-streamlit
sudo systemctl disable kappa-streamlit
sudo rm /etc/systemd/system/kappa-streamlit.service

# Eliminar archivos
rm -rf ~/spotify-kappa-streamlit

# Desinstalar dependencias (opcional)
pip3 uninstall -y streamlit pandas numpy scikit-learn
```

## Resumen de Comandos

```bash
# Instalación
tar -xzf spotify-kappa-streamlit.tar.gz
cd spotify-kappa-streamlit
pip3 install -r requirements.txt
./start.sh

# Firewall
sudo ufw allow 8501/tcp

# Background
nohup ./start.sh > kappa.log 2>&1 &

# Detener
pkill -f streamlit

# Ver logs
tail -f kappa.log
```

## Soporte

Si tienes problemas:
1. Verifica los logs: `tail -f ~/.streamlit/logs/streamlit.log`
2. Verifica que el puerto está libre: `netstat -tulpn | grep 8501`
3. Verifica que Python está instalado: `python3 --version`
4. Revisa el README.md para más información
