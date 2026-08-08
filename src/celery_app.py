from celery import Celery

# Memurai runs on localhost:6379 by default
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'

app = Celery('news_lens', 
             broker=CELERY_BROKER_URL, 
             backend=CELERY_RESULT_BACKEND)

# This config ensures Celery works smoothly on Windows
app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    worker_pool_restarts=True,
)