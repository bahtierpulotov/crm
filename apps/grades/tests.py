"""Tests for the grades app"""
import datetime
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from apps.users.models import User, Teacher, Student
from apps.courses.models import Course, StudentCourse
from apps.grades.models import DailyGrade, WeeklyExam, WeeklySummary


def setup_world():
    """Create admin, teacher, student, course, enrollment."""
    admin = User.objects.create_superuser(
        email='admin@test.com', full_name='Admin', password='adminpass'
    )
    teacher_user = User.objects.create_user(
        email='teacher@test.com', full_name='Teacher', password='pass'
    )
    teacher = Teacher.objects.create(
        user=teacher_user, specialization='Python',
        salary=2000, hire_date=datetime.date.today()
    )
    student_user = User.objects.create_user(
        email='student@test.com', full_name='Student', password='pass'
    )
    student = Student.objects.create(user=student_user)
    course = Course.objects.create(
        title='Django', teacher=teacher, price=2000,
        start_date=datetime.date.today(),
        end_date=datetime.date.today() + datetime.timedelta(days=60),
    )
    enrollment = StudentCourse.objects.create(student=student, course=course)
    return {
        'admin': admin,
        'teacher_user': teacher_user,
        'teacher': teacher,
        'student_user': student_user,
        'student': student,
        'course': course,
        'enrollment': enrollment,
    }


class DailyGradeAPITest(APITestCase):
    def setUp(self):
        self.world = setup_world()
        self.enrollment = self.world['enrollment']

    def test_teacher_can_create_daily_grade(self):
        self.client.force_authenticate(user=self.world['teacher_user'])
        url = reverse('daily-grade-list')
        data = {
            'student_course': self.enrollment.id,
            'date': str(datetime.date.today()),
            'attendance_score': 1,
            'homework_score': 5,
            'teacher_note': 'Good work',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['daily_total'], 6)

    def test_student_cannot_create_daily_grade(self):
        self.client.force_authenticate(user=self.world['student_user'])
        url = reverse('daily-grade-list')
        data = {
            'student_course': self.enrollment.id,
            'date': str(datetime.date.today()),
            'attendance_score': 1,
            'homework_score': 3,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_invalid_homework_score(self):
        self.client.force_authenticate(user=self.world['admin'])
        url = reverse('daily-grade-list')
        data = {
            'student_course': self.enrollment.id,
            'date': str(datetime.date.today()),
            'attendance_score': 1,
            'homework_score': 10,  # max is 5
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_student_sees_own_grades(self):
        DailyGrade.objects.create(
            student_course=self.enrollment,
            date=datetime.date.today(),
            attendance_score=1,
            homework_score=4,
        )
        self.client.force_authenticate(user=self.world['student_user'])
        url = reverse('daily-grade-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_duplicate_daily_grade_fails(self):
        today = datetime.date.today()
        DailyGrade.objects.create(
            student_course=self.enrollment, date=today,
            attendance_score=1, homework_score=3
        )
        self.client.force_authenticate(user=self.world['admin'])
        url = reverse('daily-grade-list')
        data = {
            'student_course': self.enrollment.id,
            'date': str(today),
            'attendance_score': 0,
            'homework_score': 2,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class WeeklyExamAPITest(APITestCase):
    def setUp(self):
        self.world = setup_world()
        self.enrollment = self.world['enrollment']

    def test_create_weekly_exam(self):
        self.client.force_authenticate(user=self.world['admin'])
        url = reverse('weekly-exam-list')
        data = {
            'student_course': self.enrollment.id,
            'week_number': 1,
            'exam_score': 65,
            'exam_date': str(datetime.date.today()),
            'exam_topic': 'Django Models',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['exam_score'], 65)

    def test_exam_score_out_of_range(self):
        self.client.force_authenticate(user=self.world['admin'])
        url = reverse('weekly-exam-list')
        data = {
            'student_course': self.enrollment.id,
            'week_number': 1,
            'exam_score': 80,  # max is 70
            'exam_date': str(datetime.date.today()),
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class WeeklySummaryTest(APITestCase):
    def setUp(self):
        self.world = setup_world()
        self.enrollment = self.world['enrollment']

    def test_grade_letter_logic(self):
        self.assertEqual(WeeklySummary.compute_grade_letter(95), 'A')
        self.assertEqual(WeeklySummary.compute_grade_letter(85), 'B')
        self.assertEqual(WeeklySummary.compute_grade_letter(75), 'C')
        self.assertEqual(WeeklySummary.compute_grade_letter(65), 'D')
        self.assertEqual(WeeklySummary.compute_grade_letter(50), 'F')

    def test_list_summaries(self):
        WeeklySummary.objects.create(
            student_course=self.enrollment,
            week_number=1,
            total_daily_score=25,
            total_exam_score=60,
            total_bonus_weekly=5,
            final_weekly_score=90,
            grade_letter='A',
        )
        self.client.force_authenticate(user=self.world['admin'])
        url = reverse('weekly-summary-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)


class ReportAPITest(APITestCase):
    def setUp(self):
        self.world = setup_world()
        self.enrollment = self.world['enrollment']
        WeeklySummary.objects.create(
            student_course=self.enrollment,
            week_number=1,
            total_daily_score=25,
            total_exam_score=60,
            total_bonus_weekly=5,
            final_weekly_score=90,
            grade_letter='A',
        )

    def test_student_progress_report_admin(self):
        self.client.force_authenticate(user=self.world['admin'])
        url = reverse(
            'student-progress-report',
            args=[self.world['student'].id]
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('courses', response.data)
        self.assertEqual(len(response.data['courses']), 1)

    def test_student_can_view_own_progress(self):
        self.client.force_authenticate(user=self.world['student_user'])
        url = reverse(
            'student-progress-report',
            args=[self.world['student'].id]
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_student_cannot_view_other_progress(self):
        other_user = User.objects.create_user(
            email='other@test.com', full_name='Other', password='pass'
        )
        other_student = Student.objects.create(user=other_user)
        self.client.force_authenticate(user=self.world['student_user'])
        url = reverse('student-progress-report', args=[other_student.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
