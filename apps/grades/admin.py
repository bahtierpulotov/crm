from django.contrib import admin
from .models import DailyGrade, WeeklyExam, WeeklySummary


@admin.register(DailyGrade)
class DailyGradeAdmin(admin.ModelAdmin):
    list_display = ('student_course', 'date', 'attendance_score', 'homework_score', 'bonus_score')
    list_filter = ('attendance_score', 'date')
    search_fields = ('student_course__student__user__full_name',)
    date_hierarchy = 'date'


@admin.register(WeeklyExam)
class WeeklyExamAdmin(admin.ModelAdmin):
    list_display = ('student_course', 'week_number', 'exam_score', 'exam_date')
    list_filter = ('week_number',)
    search_fields = ('student_course__student__user__full_name', 'exam_topic')


@admin.register(WeeklySummary)
class WeeklySummaryAdmin(admin.ModelAdmin):
    list_display = ('student_course', 'week_number', 'final_weekly_score', 'grade_letter', 'calculated_at')
    list_filter = ('grade_letter', 'week_number')
    search_fields = ('student_course__student__user__full_name',)
    readonly_fields = ('calculated_at',)
