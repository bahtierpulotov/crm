from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from apps.users.models import User, Teacher, Student
import datetime


def create_admin():
    return User.objects.create_superuser(
        email='admin@test.com',
        full_name='Admin User',
        password='adminpass123'
    )


def create_teacher_user():
    user = User.objects.create_user(
        email='teacher@test.com',
        full_name='Test Teacher',
        password='teacherpass123'
    )
    teacher = Teacher.objects.create(
        user=user,
        specialization='Python',
        salary=2000,
        hire_date=datetime.date.today()
    )
    return user, teacher


def create_student_user():
    user = User.objects.create_user(
        email='student@test.com',
        full_name='Test Student',
        password='studentpass123'
    )
    student = Student.objects.create(user=user, level='Beginner')
    return user, student


class UserModelTest(TestCase):
    def test_create_user(self):
        user = User.objects.create_user(
            email='user@test.com',
            full_name='Test User',
            password='pass123'
        )
        self.assertEqual(user.email, 'user@test.com')
        self.assertTrue(user.check_password('pass123'))
        self.assertFalse(user.is_staff)

    def test_create_superuser(self):
        admin = create_admin()
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)

    def test_user_str(self):
        user = User.objects.create_user(
            email='str@test.com',
            full_name='Str User',
            password='pass'
        )
        self.assertIn('Str User', str(user))


class TeacherModelTest(TestCase):
    def test_create_teacher(self):
        _, teacher = create_teacher_user()
        self.assertEqual(teacher.specialization, 'Python')
        self.assertIn('Test Teacher', str(teacher))


class StudentModelTest(TestCase):
    def test_create_student(self):
        _, student = create_student_user()
        self.assertEqual(student.level, 'Beginner')
        self.assertEqual(str(student), 'Test Student')


class AuthAPITest(APITestCase):
    def setUp(self):
        self.admin = create_admin()

    def test_obtain_token(self):
        url = reverse('token_obtain_pair')
        data = {'email': 'admin@test.com', 'password': 'adminpass123'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_invalid_credentials(self):
        url = reverse('token_obtain_pair')
        data = {'email': 'admin@test.com', 'password': 'wrongpass'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class TeacherAPITest(APITestCase):
    def setUp(self):
        self.admin = create_admin()
        self.client.force_authenticate(user=self.admin)

    def test_list_teachers(self):
        create_teacher_user()
        url = reverse('teacher-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data['count'], 1)

    def test_create_teacher(self):
        url = reverse('teacher-list')
        data = {
            'email': 'newteacher@test.com',
            'full_name': 'New Teacher',
            'password': 'pass123456',
            'specialization': 'English',
            'salary': '1500.00',
            'hire_date': '2026-01-01',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['specialization'], 'English')

    def test_create_teacher_forbidden_for_non_admin(self):
        teacher_user, _ = create_teacher_user()
        self.client.force_authenticate(user=teacher_user)
        url = reverse('teacher-list')
        data = {
            'email': 'another@test.com',
            'full_name': 'Another',
            'password': 'pass123',
            'specialization': 'Math',
            'salary': '1000',
            'hire_date': '2026-01-01',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class StudentAPITest(APITestCase):
    def setUp(self):
        self.admin = create_admin()
        self.client.force_authenticate(user=self.admin)

    def test_list_students(self):
        create_student_user()
        url = reverse('student-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_student(self):
        url = reverse('student-list')
        data = {
            'email': 'newstudent@test.com',
            'full_name': 'New Student',
            'password': 'pass123456',
            'level': 'Intermediate',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['level'], 'Intermediate')

    def test_student_cannot_create_student(self):
        student_user, _ = create_student_user()
        self.client.force_authenticate(user=student_user)
        url = reverse('student-list')
        data = {
            'email': 'another@test.com',
            'full_name': 'Another Student',
            'password': 'pass123',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
