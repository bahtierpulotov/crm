from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from drf_spectacular.utils import extend_schema, extend_schema_view

from .models import Payment
from .serializers import PaymentSerializer, PaymentStatusUpdateSerializer
from apps.users.permissions import IsAdmin


@extend_schema_view(
    list=extend_schema(tags=['💰 Payments']),
    retrieve=extend_schema(tags=['💰 Payments']),
    create=extend_schema(tags=['💰 Payments']),
    partial_update=extend_schema(tags=['💰 Payments']),
    destroy=extend_schema( tags=['💰 Payments']),
)
class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.select_related(
        'student_course__student__user',
        'student_course__course'
    ).all()
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['status', 'student_course']
    ordering_fields = ['due_date', 'amount']
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def get_serializer_class(self):
        if self.action == 'partial_update':
            return PaymentStatusUpdateSerializer
        return PaymentSerializer

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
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


@extend_schema(
    description='Returns all overdue/pending payments with total amount due.',
    tags=['📈 Reports'],
)


@api_view(['GET'])
@permission_classes([IsAdmin])
def pending_payments_report(request):
    today = timezone.now().date()
    pending = Payment.objects.filter(status='pending').select_related(
        'student_course__student__user',
        'student_course__course'
    ).order_by('due_date')

    total_amount = sum(p.amount for p in pending)

    payments_data = [
        {
            'id': p.id,
            'student_name': p.student_course.student.user.full_name,
            'course_title': p.student_course.course.title,
            'amount': float(p.amount),
            'due_date': p.due_date,
            'days_overdue': max((today - p.due_date).days, 0),
        }
        for p in pending
    ]

    return Response({
        'total_pending': len(payments_data),
        'total_amount_due': float(total_amount),
        'payments': payments_data,
    })
