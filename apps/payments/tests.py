import datetime
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from apps.users.models import User, Teacher, Student
from apps.courses.models import Course, StudentCourse
from apps.payments.models import Payment


def setup_world():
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
        'student_user': student_user,
        'student': student,
        'enrollment': enrollment,
    }


class PaymentAPITest(APITestCase):
    def setUp(self):
        self.world = setup_world()
        self.enrollment = self.world['enrollment']

    def test_admin_can_create_payment(self):
        self.client.force_authenticate(user=self.world['admin'])
        url = reverse('payment-list')
        data = {
            'student_course': self.enrollment.id,
            'amount': '2000.00',
            'due_date': str(datetime.date.today() + datetime.timedelta(days=30)),
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'pending')

    def test_student_cannot_create_payment(self):
        self.client.force_authenticate(user=self.world['student_user'])
        url = reverse('payment-list')
        data = {
            'student_course': self.enrollment.id,
            'amount': '2000.00',
            'due_date': str(datetime.date.today()),
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_mark_payment_as_paid(self):
        payment = Payment.objects.create(
            student_course=self.enrollment,
            amount=2000,
            due_date=datetime.date.today()
        )
        self.client.force_authenticate(user=self.world['admin'])
        url = reverse('payment-detail', args=[payment.id])
        data = {
            'status': 'paid',
            'payment_date': str(datetime.date.today()),
        }
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        payment.refresh_from_db()
        self.assertEqual(payment.status, 'paid')

    def test_student_sees_own_payments(self):
        Payment.objects.create(
            student_course=self.enrollment,
            amount=2000,
            due_date=datetime.date.today()
        )
        self.client.force_authenticate(user=self.world['student_user'])
        url = reverse('payment-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_pending_payments_report_admin(self):
        Payment.objects.create(
            student_course=self.enrollment,
            amount=1500,
            due_date=datetime.date.today() - datetime.timedelta(days=5)
        )
        self.client.force_authenticate(user=self.world['admin'])
        url = reverse('pending-payments-report')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_pending'], 1)
        self.assertGreater(response.data['payments'][0]['days_overdue'], 0)

    def test_pending_payments_forbidden_for_student(self):
        self.client.force_authenticate(user=self.world['student_user'])
        url = reverse('pending-payments-report')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
