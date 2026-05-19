from django.contrib import admin
from .models import Course, StudentCourse


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'teacher', 'price', 'start_date', 'end_date', 'max_students')
    list_filter = ('teacher',)
    search_fields = ('title', 'teacher__user__full_name')


@admin.register(StudentCourse)
class StudentCourseAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'status', 'enrollment_date')
    list_filter = ('status',)
    search_fields = ('student__user__full_name', 'course__title')
