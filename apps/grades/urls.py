from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DailyGradeViewSet,
    WeeklyExamViewSet,
    WeeklySummaryViewSet,
    student_progress_report,
    course_weekly_scores_report,
)

router = DefaultRouter()
router.register('daily-grades', DailyGradeViewSet, basename='daily-grade')
router.register('weekly-exams', WeeklyExamViewSet, basename='weekly-exam')
router.register('weekly-summaries', WeeklySummaryViewSet, basename='weekly-summary')

urlpatterns = [
    path('', include(router.urls)),

    # Custom report endpoints
    path(
        'reports/student/<int:student_id>/progress/',
        student_progress_report,
        name='student-progress-report'
    ),
    path(
        'reports/course/<int:course_id>/weekly-scores/',
        course_weekly_scores_report,
        name='course-weekly-scores-report'
    ),
]
