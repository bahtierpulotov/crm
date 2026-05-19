from celery import shared_task
import logging
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task(name='apps.courses.tasks.update_course_status')
def update_course_status():
    from .models import Course, StudentCourse

    today = timezone.now().date()
    expired_courses = Course.objects.filter(end_date__lt=today)
    updated = StudentCourse.objects.filter(
        course__in=expired_courses,
        status='active'
    ).update(status='graduated')

    logger.info(f'[update_course_status] Graduated {updated} student-course records.')
    return updated
