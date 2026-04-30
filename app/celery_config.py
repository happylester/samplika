from celery.schedules import crontab

celery beat configuration
celery_app.conf.beat_schedule = {
    "check-expiring-samples-every-day": {
        "task": "app.tasks.check_expiring_samples",
        "schedule": crontab(hour=8, minute=0),  # Каждый день в 8:00
    },
    "check-low-quantity-every-day": {
        "task": "app.tasks.check_low_quantity_samples",
        "schedule": crontab(hour=9, minute=0),  # Каждый день в 9:00
    },
    "send-scheduled-reminders-every-hour": {
        "task": "app.tasks.send_scheduled_reminders",
        "schedule": crontab(minute=0),  # Каждый час
    },
}
