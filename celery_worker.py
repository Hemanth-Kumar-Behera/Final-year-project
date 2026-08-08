# celery_worker.py (Place in your ROOT folder)
import os
from src.worker import app, sync_global_news, process_ocr_upload

# This file acts as the "Switchboard"
# When you run: celery -A celery_worker worker
# It looks here to find the 'app' and the tasks.

if __name__ == "__main__":
    app.start()