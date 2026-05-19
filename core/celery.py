"""EduTrack CRM - Celery Configuration"""
import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

app = Celery('edutrack')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# ─── Periodic Task Schedule ───────────────────────────────────────────────────
app.conf.beat_schedule = {
    # Every Friday at 18:00 - generate weekly summaries
    'generate-weekly-summaries': {
        'task': 'apps.grades.tasks.generate_weekly_summaries',
        'schedule': crontab(hour=18, minute=0, day_of_week='friday'),
    },
    # Every day at 09:00 - send payment reminders
    'send-payment-reminders': {
        'task': 'apps.payments.tasks.send_payment_reminders',
        'schedule': crontab(hour=9, minute=0),
    },
    # Every day at 00:00 - update course statuses
    'update-course-status': {
        'task': 'apps.courses.tasks.update_course_status',
        'schedule': crontab(hour=0, minute=0),
    },
}
