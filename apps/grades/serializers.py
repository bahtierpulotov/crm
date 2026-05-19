"""Grades app serializers"""
from rest_framework import serializers
from .models import DailyGrade, WeeklyExam, WeeklySummary


class DailyGradeSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(
        source='student_course.student.user.full_name',
        read_only=True
    )
    daily_total = serializers.IntegerField(read_only=True)

    class Meta:
        model = DailyGrade
        fields = [
            'id', 'student_course', 'student_name',
            'date', 'attendance_score', 'homework_score',
            'bonus_score', 'daily_total', 'teacher_note',
        ]
        read_only_fields = ['id']

    def validate_homework_score(self, value):
        if not (0 <= value <= 5):
            raise serializers.ValidationError('homework_score must be between 0 and 5.')
        return value

    def validate_bonus_score(self, value):
        if not (0 <= value <= 10):
            raise serializers.ValidationError('bonus_score must be between 0 and 10.')
        return value


class WeeklyExamSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(
        source='student_course.student.user.full_name',
        read_only=True
    )
    course_title = serializers.CharField(
        source='student_course.course.title',
        read_only=True
    )

    class Meta:
        model = WeeklyExam
        fields = [
            'id', 'student_course', 'student_name', 'course_title',
            'week_number', 'exam_score', 'exam_date', 'exam_topic',
        ]
        read_only_fields = ['id']

    def validate_exam_score(self, value):
        if not (0 <= value <= 70):
            raise serializers.ValidationError('exam_score must be between 0 and 70.')
        return value


class WeeklySummarySerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(
        source='student_course.student.user.full_name',
        read_only=True
    )
    course_title = serializers.CharField(
        source='student_course.course.title',
        read_only=True
    )

    class Meta:
        model = WeeklySummary
        fields = [
            'id', 'student_course', 'student_name', 'course_title',
            'week_number', 'total_daily_score', 'total_exam_score',
            'total_bonus_weekly', 'final_weekly_score', 'grade_letter',
            'calculated_at',
        ]
        read_only_fields = ['id', 'calculated_at']
