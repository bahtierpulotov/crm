"""Courses app views"""
from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from drf_spectacular.utils import extend_schema_view, extend_schema

from .models import Course, StudentCourse
from .serializers import (
    CourseSerializer, CourseListSerializer, StudentCourseSerializer
)
from apps.users.permissions import IsAdmin, IsAdminOrReadOnly


@extend_schema_view(
    list=extend_schema(tags=['📚 Courses']),
    retrieve=extend_schema(tags=['📚 Courses']),
    create=extend_schema(tags=['📚 Courses']),
    update=extend_schema(tags=['📚 Courses']),
    partial_update=extend_schema(tags=['📚 Courses']),
    destroy=extend_schema(tags=['📚 Courses']),
)
class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.select_related('teacher__user').prefetch_related('enrollments').all()
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['teacher']
    search_fields = ['title', 'description', 'teacher__user__full_name']
    ordering_fields = ['start_date', 'price', 'title']

    def get_serializer_class(self):
        if self.action == 'list':
            return CourseListSerializer
        return CourseSerializer


@extend_schema_view(
    list=extend_schema(tags=['🎒 Student Courses']),
    retrieve=extend_schema(tags=['🎒 Student Courses']),
    create=extend_schema(tags=['🎒 Student Courses']),
    partial_update=extend_schema(tags=['🎒 Student Courses']),
    destroy=extend_schema(tags=['🎒 Student Courses']),
)
class StudentCourseViewSet(viewsets.ModelViewSet):
    queryset = StudentCourse.objects.select_related(
        'student__user', 'course__teacher__user'
    ).all()
    serializer_class = StudentCourseSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['status', 'student', 'course']
    search_fields = ['student__user__full_name', 'course__title']
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def get_permissions(self):
        if self.action in ('create', 'destroy', 'partial_update'):
            return [IsAdmin()]
        return super().get_permissions()

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.is_staff:
            return qs
        if hasattr(user, 'teacher_profile'):
            return qs.filter(course__teacher=user.teacher_profile)
        if hasattr(user, 'student_profile'):
            return qs.filter(student=user.student_profile)
        return qs.none()
