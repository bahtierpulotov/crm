import logging
from celery import shared_task
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings

logger = logging.getLogger(__name__)


@shared_task(name='apps.payments.tasks.send_payment_reminders')
def send_payment_reminders():
    from .models import Payment

    today = timezone.now().date()
    overdue_payments = Payment.objects.filter(
        status='pending',
        due_date__lt=today
    ).select_related(
        'student_course__student__user',
        'student_course__course'
    )

    sent_count = 0
    for payment in overdue_payments:
        student = payment.student_course.student
        course = payment.student_course.course
        email = student.user.email
        days_late = (today - payment.due_date).days

        subject = f'[EduTrack] Payment reminder — {course.title}'
        message = (
            f'Dear {student.user.full_name},\n\n'
            f'This is a reminder that your payment of {payment.amount} '
            f'for the course "{course.title}" was due on {payment.due_date} '
            f'({days_late} day(s) ago).\n\n'
            f'Please make your payment as soon as possible.\n\n'
            f'EduTrack CRM'
        )

        try:
            send_mail(
                subject,
                message,
                settings.EMAIL_HOST_USER or 'noreply@edutrack.com',
                [email],
                fail_silently=False,
            )
            sent_count += 1
            logger.info(f'[send_payment_reminders] Reminder sent to {email}')
        except Exception as e:
            logger.error(f'[send_payment_reminders] Failed to send to {email}: {e}')

    logger.info(f'[send_payment_reminders] Total sent: {sent_count}')
    return sent_count
