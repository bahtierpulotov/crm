"""Custom permission classes for EduTrack CRM"""
from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Only admin users (is_staff=True)."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)


class IsTeacher(BasePermission):
    """User must have a teacher_profile."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, 'teacher_profile')
        )


class IsStudent(BasePermission):
    """User must have a student_profile."""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, 'student_profile')
        )


class IsAdminOrTeacher(BasePermission):
    """Admin or teacher."""
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        return request.user.is_staff or hasattr(request.user, 'teacher_profile')


class IsAdminOrReadOnly(BasePermission):
    """Anyone authenticated can read; only admin can write."""
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        return request.user.is_staff


class IsTeacherOfCourse(BasePermission):
    """Teacher can only manage grades/exams for their own courses."""
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        if hasattr(request.user, 'teacher_profile'):
            # obj is a StudentCourse or DailyGrade/WeeklyExam
            course = getattr(obj, 'course', None) or getattr(
                getattr(obj, 'student_course', None), 'course', None
            )
            if course:
                return course.teacher == request.user.teacher_profile
        return False


class CanViewOwnData(BasePermission):
    """Student can only view their own data."""
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        if hasattr(request.user, 'teacher_profile'):
            return True
        if hasattr(request.user, 'student_profile'):
            student = request.user.student_profile
            # obj may be a StudentCourse, DailyGrade, Payment, etc.
            sc = getattr(obj, 'student_course', obj)
            return getattr(sc, 'student_id', None) == student.id
        return False
