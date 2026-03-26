# Download Telegram Videos

Script para descargar automáticamente todos los videos de un canal de Telegram.

## Requisitos

- Python 3.8+
- Credenciales de la API de Telegram (obtener en https://my.telegram.org -> "API development tools")

## Instalación

```bash
# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

## Configuración

```bash
cp .env.example .env
```

Edita `.env` con tus datos:

- `TELEGRAM_API_ID` — API ID (número) de my.telegram.org
- `TELEGRAM_API_HASH` — API Hash de my.telegram.org
- `TELEGRAM_CHANNEL` — enlace del canal (ej: `@nombre_canal` o `https://t.me/+AbCdEfG123` para canales privados)

## Uso

```bash
python download.py
```

La primera vez te pedirá:
1. Tu número de teléfono (con código de país, ej: `+34612345678`)
2. El código de verificación (llega como mensaje en Telegram)
3. Tu contraseña de 2FA (si la tienes activada)

Los videos se guardan en `downloads/`. Si interrumpes la descarga, al volver a ejecutar continúa donde lo dejó.
