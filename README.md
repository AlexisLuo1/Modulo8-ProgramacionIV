# Biblioteca personal — Envío de correos asíncrono con Celery + KeyDB

Este proyecto es una demostración de cómo integrar Celery (con KeyDB/Redis como broker) y Flask-Mail para enviar correos electrónicos de forma asíncrona al añadir o eliminar libros.

Requisitos
- Python 3.8+
- KeyDB o Redis ejecutándose y accesible

Instalación

1. Crear y activar un virtualenv

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Copiar `.env.example` a `.env` y ajustar valores (SMTP y `CELERY_BROKER_URL` apuntando a KeyDB)

3. Levantar KeyDB/Redis (local o remoto)

Ejecutar la aplicación en desarrollo

1. Arrancar el worker de Celery (en una terminal):

```powershell
celery -A celery_app.celery worker --loglevel=info
```

2. Arrancar la app Flask (en otra terminal):

```powershell
python app.py
```

Pruebas rápidas
- Abrir `http://127.0.0.1:5000/`, añadir un libro y proporcionar un correo. El envío será encolado por Celery.
- Revisar los logs del worker para ver el intento de envío y reintentos en caso de errores de conexión SMTP.

Producción
- Se diseñó para ser compatible con Gunicorn + Nginx. Inicie Gunicorn apuntando a `app:app` y configure Nginx como reverse proxy.
- Asegúrese de ejecutar KeyDB en producción y de configurar variables de entorno seguras.
