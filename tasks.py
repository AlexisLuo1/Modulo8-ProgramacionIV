from celery_app import celery
from flask_mail import Mail, Message
from jinja2 import Environment, FileSystemLoader, select_autoescape
from celery.utils.log import get_task_logger
import os

logger = get_task_logger(__name__)

TEMPLATES_PATH = os.path.join(os.path.dirname(__file__), 'templates')
env = Environment(
    loader=FileSystemLoader(TEMPLATES_PATH),
    autoescape=select_autoescape(['html', 'xml'])
)


@celery.task(bind=True, max_retries=3)
def send_book_email(self, recipient, subject, template_name, context):
    """Tarea Celery para enviar un email usando Flask-Mail dentro del contexto creado en `celery_app.ContextTask`.

    - `recipient`: dirección email de destino
    - `subject`: asunto del correo
    - `template_name`: ruta dentro de `templates/` (p. ej. `email/new_book.html`)
    - `context`: dict con variables de plantilla
    """
    from flask import current_app
    try:
        mail = Mail(current_app)
        template = env.get_template(template_name)
        html_body = template.render(**context)
        msg = Message(subject=subject, recipients=[recipient], html=html_body)
        mail.send(msg)
        logger.info('Email sent to %s', recipient)
    except Exception as exc:
        logger.exception('Error sending email to %s', recipient)
        try:
            raise self.retry(exc=exc, countdown=30)
        except self.MaxRetriesExceededError:
            logger.error('Max retries exceeded for sending email to %s', recipient)
