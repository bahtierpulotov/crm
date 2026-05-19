"""Courses app serializers"""
from rest_framework import serializers
from .models import Course, StudentCourse
from apps.users.serializers import TeacherSerializer


class StudentEnrollmentSerializer(serializers.ModelSerializer):
    student_id = serializers.IntegerField(source='student.id', read_only=True)
    full_name = serializers.CharField(source='student.user.full_name', read_only=True)

    class Meta:
        model = StudentCourse
        fields = ['student_id', 'full_name', 'status', 'enrollment_date']


class CourseSerializer(serializers.ModelSerializer):
    teacher = TeacherSerializer(read_only=True)
    teacher_id = serializers.PrimaryKeyRelatedField(
        queryset=__import__('apps.users.models', fromlist=['Teacher']).Teacher.objects.all(),
        source='teacher',
        write_only=True
    )
    students = StudentEnrollmentSerializer(
        source='enrollments',
        many=True,
        read_only=True
    )
    total_students = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            'id', 'title', 'description',
            'teacher', 'teacher_id',
            'price', 'start_date', 'end_date',
            'max_students', 'total_students',
            'students',
        ]

    def get_total_students(self, obj):
        return obj.enrollments.filter(status='active').count()


class CourseListSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source='teacher.user.full_name', read_only=True)
    total_students = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            'id', 'title', 'teacher_name',
            'price', 'start_date', 'end_date',
            'max_students', 'total_students',
        ]

    def get_total_students(self, obj):
        return obj.enrollments.filter(status='active').count()


class StudentCourseSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.user.full_name', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)

    class Meta:
        model = StudentCourse
        fields = [
            'id', 'student', 'student_name',
            'course', 'course_title',
            'enrollment_date', 'status',
        ]
        read_only_fields = ['id', 'enrollment_date']
