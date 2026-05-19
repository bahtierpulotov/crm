"""Grades app views + custom report endpoints"""
from django.db.models import Avg, Sum, Count
from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from drf_spectacular.utils import extend_schema, extend_schema_view

from .models import DailyGrade, WeeklyExam, WeeklySummary
from .serializers import DailyGradeSerializer, WeeklyExamSerializer, WeeklySummarySerializer
from apps.users.permissions import IsAdmin, IsAdminOrTeacher
from apps.courses.models import StudentCourse
from apps.users.models import Student



@extend_schema_view(
    list=extend_schema(tags=['📝 Daily Grades']),
    retrieve=extend_schema( tags=['📝 Daily Grades']),
    create=extend_schema( tags=['📝 Daily Grades']),
    update=extend_schema( tags=['📝 Daily Grades']),
    partial_update=extend_schema( tags=['📝 Daily Grades']),
    destroy=extend_schema( tags=['📝 Daily Grades']),
)
class DailyGradeViewSet(viewsets.ModelViewSet):
    queryset = DailyGrade.objects.select_related(
        'student_course__student__user',
        'student_course__course__teacher__user'
    ).all()
    serializer_class = DailyGradeSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['student_course', 'date', 'attendance_score']
    ordering_fields = ['date']

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update'):
            return [IsAdminOrTeacher()]
        if self.action == 'destroy':
            return [IsAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.is_staff:
            return qs
        if hasattr(user, 'teacher_profile'):
            return qs.filter(student_course__course__teacher=user.teacher_profile)
        if hasattr(user, 'student_profile'):
            return qs.filter(student_course__student=user.student_profile)
        return qs.none()



@extend_schema_view(
    list=extend_schema( tags=['📊 Weekly Exams']),
    retrieve=extend_schema( tags=['📊 Weekly Exams']),
    create=extend_schema( tags=['📊 Weekly Exams']),
    update=extend_schema( tags=['📊 Weekly Exams']),
    partial_update=extend_schema( tags=['📊 Weekly Exams']),
    destroy=extend_schema( tags=['📊 Weekly Exams']),
)
class WeeklyExamViewSet(viewsets.ModelViewSet):
    queryset = WeeklyExam.objects.select_related(
        'student_course__student__user',
        'student_course__course'
    ).all()
    serializer_class = WeeklyExamSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['student_course', 'week_number']
    ordering_fields = ['week_number', 'exam_date']

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update'):
            return [IsAdminOrTeacher()]
        if self.action == 'destroy':
            return [IsAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.is_staff:
            return qs
        if hasattr(user, 'teacher_profile'):
            return qs.filter(student_course__course__teacher=user.teacher_profile)
        if hasattr(user, 'student_profile'):
            return qs.filter(student_course__student=user.student_profile)
        return qs.none()



@extend_schema_view(
    list=extend_schema( tags=['🏆 Weekly Summaries']),
    retrieve=extend_schema( tags=['🏆 Weekly Summaries']),
)
class WeeklySummaryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = WeeklySummary.objects.select_related(
        'student_course__student__user',
        'student_course__course'
    ).all()
    serializer_class = WeeklySummarySerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['student_course', 'week_number', 'grade_letter']
    ordering_fields = ['week_number', 'final_weekly_score']

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.is_staff:
            return qs
        if hasattr(user, 'teacher_profile'):
            return qs.filter(student_course__course__teacher=user.teacher_profile)
        if hasattr(user, 'student_profile'):
            return qs.filter(student_course__student=user.student_profile)
        return qs.none()



@extend_schema(
    description='Returns all courses, weekly summaries, and attendance stats for a student.',
    tags=['📈 Reports'],
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def student_progress_report(request, student_id):
    user = request.user

    # Access control
    if not user.is_staff and not hasattr(user, 'teacher_profile'):
        if hasattr(user, 'student_profile'):
            if user.student_profile.id != student_id:
                return Response(
                    {'detail': 'You can only view your own progress.'},
                    status=status.HTTP_403_FORBIDDEN
                )
        else:
            return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

    student = get_object_or_404(Student, pk=student_id)
    enrollments = StudentCourse.objects.filter(
        student=student
    ).select_related('course__teacher__user').prefetch_related(
        'weekly_summaries', 'daily_grades'
    )

    courses_data = []
    for enrollment in enrollments:
        summaries = enrollment.weekly_summaries.all().order_by('week_number')
        daily_grades = enrollment.daily_grades.all()

        total_days = daily_grades.count()
        attended_days = daily_grades.filter(attendance_score=1).count()
        avg_attendance = round((attended_days / total_days * 100), 1) if total_days else 0

        avg_score = (
            summaries.aggregate(avg=Avg('final_weekly_score'))['avg'] or 0
        )

        courses_data.append({
            'course_id': enrollment.course.id,
            'course_title': enrollment.course.title,
            'teacher': enrollment.course.teacher.user.full_name,
            'status': enrollment.status,
            'enrollment_date': enrollment.enrollment_date,
            'weekly_summaries': [
                {
                    'week': s.week_number,
                    'final_score': s.final_weekly_score,
                    'grade_letter': s.grade_letter,
                }
                for s in summaries
            ],
            'average_score': round(avg_score, 1),
            'average_attendance': avg_attendance,
        })

    return Response({
        'student_id': student.id,
        'student_name': student.user.full_name,
        'courses': courses_data,
    })


@extend_schema(
   
    description='Returns all students weekly scores for a given course.',
    tags=['📈 Reports'],
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def course_weekly_scores_report(request, course_id):
    """
    GET /api/reports/course/{id}/weekly-scores/
    """
    from apps.courses.models import Course
    course = get_object_or_404(Course, pk=course_id)

    user = request.user
    if not user.is_staff and not hasattr(user, 'teacher_profile'):
        return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)
    if hasattr(user, 'teacher_profile') and course.teacher != user.teacher_profile:
        return Response({'detail': 'You are not the teacher of this course.'}, status=status.HTTP_403_FORBIDDEN)

    enrollments = StudentCourse.objects.filter(
        course=course
    ).select_related('student__user').prefetch_related('weekly_summaries')

    students_data = []
    for enrollment in enrollments:
        summaries = enrollment.weekly_summaries.all().order_by('week_number')
        students_data.append({
            'student_id': enrollment.student.id,
            'student_name': enrollment.student.user.full_name,
            'status': enrollment.status,
            'weekly_scores': [
                {
                    'week': s.week_number,
                    'daily': s.total_daily_score,
                    'exam': s.total_exam_score,
                    'bonus': s.total_bonus_weekly,
                    'total': s.final_weekly_score,
                    'grade': s.grade_letter,
                }
                for s in summaries
            ],
        })

    return Response({
        'course_id': course.id,
        'course_title': course.title,
        'teacher': course.teacher.user.full_name,
        'total_students': len(students_data),
        'students': students_data,
    })
