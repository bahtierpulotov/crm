"""Grades Celery tasks"""
import logging
from celery import shared_task
from django.db.models import Sum

logger = logging.getLogger(__name__)


@shared_task(name='apps.grades.tasks.generate_weekly_summaries')
def generate_weekly_summaries():
    """
    Every Friday at 18:00 — compute WeeklySummary for all active StudentCourses.

    Logic:
      - total_daily_score  = sum of (attendance + homework) for the week   → max 30
      - total_exam_score   = exam_score from WeeklyExam                    → max 70
      - total_bonus_weekly = sum of bonus_score for the week               → max 10
      - final_weekly_score = daily + exam + bonus (capped at 100)
      - grade_letter       = computed from final_weekly_score
    """
    from apps.courses.models import StudentCourse
    from apps.grades.models import DailyGrade, WeeklyExam, WeeklySummary
    from django.utils import timezone
    import datetime

    today = timezone.now().date()
    # Determine week number based on ISO week of current date
    week_number = today.isocalendar()[1]

    # Get the Monday of the current week
    monday = today - datetime.timedelta(days=today.weekday())
    friday = monday + datetime.timedelta(days=4)

    created_count = 0
    updated_count = 0

    active_enrollments = StudentCourse.objects.filter(status='active').select_related(
        'student__user', 'course'
    )

    for enrollment in active_enrollments:
        # Sum daily grades for Mon–Fri of current week
        daily_agg = DailyGrade.objects.filter(
            student_course=enrollment,
            date__range=(monday, friday)
        ).aggregate(
            daily_sum=Sum('attendance_score') + Sum('homework_score'),
            bonus_sum=Sum('bonus_score')
        )

        # Separately compute so we handle None safely
        daily_grades_qs = DailyGrade.objects.filter(
            student_course=enrollment,
            date__range=(monday, friday)
        )
        total_attendance = sum(d.attendance_score for d in daily_grades_qs)
        total_homework = sum(d.homework_score for d in daily_grades_qs)
        total_bonus = sum(d.bonus_score for d in daily_grades_qs)

        total_daily = min(total_attendance + total_homework, 30)
        total_bonus = min(total_bonus, 10)

        # Get exam score for this week
        try:
            exam = WeeklyExam.objects.get(
                student_course=enrollment,
                week_number=week_number
            )
            total_exam = min(exam.exam_score, 70)
        except WeeklyExam.DoesNotExist:
            total_exam = 0

        final_score = min(total_daily + total_exam + total_bonus, 100)
        grade_letter = WeeklySummary.compute_grade_letter(final_score)

        summary, created = WeeklySummary.objects.update_or_create(
            student_course=enrollment,
            week_number=week_number,
            defaults={
                'total_daily_score': total_daily,
                'total_exam_score': total_exam,
                'total_bonus_weekly': total_bonus,
                'final_weekly_score': final_score,
                'grade_letter': grade_letter,
            }
        )

        if created:
            created_count += 1
        else:
            updated_count += 1

    logger.info(
        f'[generate_weekly_summaries] Week {week_number}: '
        f'created={created_count}, updated={updated_count}'
    )
    return {'created': created_count, 'updated': updated_count}
