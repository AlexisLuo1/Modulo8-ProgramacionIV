from celery import Celery
from dotenv import load_dotenv
import os
from flask import Flask

load_dotenv()

def make_celery():
    broker = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0')
    celery = Celery('modulo8', broker=broker)
    celery.conf.update(result_backend=os.getenv('CELERY_RESULT_BACKEND', None))

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            
            app = Flask('worker')
            app.config.update(
                MAIL_SERVER=os.getenv('MAIL_SERVER'),
                MAIL_PORT=int(os.getenv('MAIL_PORT', 587)),
                MAIL_USERNAME=os.getenv('MAIL_USERNAME'),
                MAIL_PASSWORD=os.getenv('MAIL_PASSWORD'),
                MAIL_USE_TLS=os.getenv('MAIL_USE_TLS', 'True') in ['True', 'true', '1'],
                MAIL_DEFAULT_SENDER=os.getenv('MAIL_DEFAULT_SENDER', os.getenv('MAIL_USERNAME'))
            )
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery


celery = make_celery()
