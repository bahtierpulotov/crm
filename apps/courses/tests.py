"""Tests for the courses app"""
import datetime
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from apps.users.models import User, Teacher, Student
from apps.courses.models import Course, StudentCourse


def make_admin():
    return User.objects.create_superuser(
        email='admin@test.com', full_name='Admin', password='adminpass'
    )


def make_teacher():
    user = User.objects.create_user(
        email='teacher@test.com', full_name='Teacher', password='pass'
    )
    teacher = Teacher.objects.create(
        user=user, specialization='Python',
        salary=2000, hire_date=datetime.date.today()
    )
    return user, teacher


def make_student():
    user = User.objects.create_user(
        email='student@test.com', full_name='Student', password='pass'
    )
    student = Student.objects.create(user=user)
    return user, student


def make_course(teacher):
    return Course.objects.create(
        title='Python Django',
        teacher=teacher,
        price=2000,
        start_date=datetime.date.today(),
        end_date=datetime.date.today() + datetime.timedelta(days=60),
    )


class CourseAPITest(APITestCase):
    def setUp(self):
        self.admin = make_admin()
        _, self.teacher = make_teacher()
        self.course = make_course(self.teacher)

    def test_list_courses_authenticated(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse('course-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_retrieve_course(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse('course-detail', args=[self.course.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Python Django')

    def test_create_course_admin(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse('course-list')
        data = {
            'title': 'English A1',
            'teacher_id': self.teacher.id,
            'price': '1500.00',
            'start_date': '2026-06-01',
            'end_date': '2026-09-01',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_course_forbidden_for_teacher(self):
        teacher_user = User.objects.get(email='teacher@test.com')
        self.client.force_authenticate(user=teacher_user)
        url = reverse('course-list')
        data = {
            'title': 'New Course',
            'teacher_id': self.teacher.id,
            'price': '1000.00',
            'start_date': '2026-06-01',
            'end_date': '2026-09-01',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_cannot_list(self):
        url = reverse('course-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class StudentCourseAPITest(APITestCase):
    def setUp(self):
        self.admin = make_admin()
        _, self.teacher = make_teacher()
        _, self.student = make_student()
        self.course = make_course(self.teacher)

    def test_enroll_student_admin(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse('student-course-list')
        data = {'student': self.student.id, 'course': self.course.id}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'active')

    def test_duplicate_enrollment_fails(self):
        self.client.force_authenticate(user=self.admin)
        StudentCourse.objects.create(student=self.student, course=self.course)
        url = reverse('student-course-list')
        data = {'student': self.student.id, 'course': self.course.id}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_student_sees_own_enrollment(self):
        student_user = User.objects.get(email='student@test.com')
        sc = StudentCourse.objects.create(student=self.student, course=self.course)
        self.client.force_authenticate(user=student_user)
        url = reverse('student-course-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
