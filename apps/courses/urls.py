from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CourseViewSet, StudentCourseViewSet

router = DefaultRouter()
router.register('courses', CourseViewSet, basename='course')
router.register('student-courses', StudentCourseViewSet, basename='student-course')

urlpatterns = [
    path('', include(router.urls)),
]
