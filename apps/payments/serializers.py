from rest_framework import serializers
from django.utils import timezone
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(
        source='student_course.student.user.full_name',
        read_only=True
    )
    course_title = serializers.CharField(
        source='student_course.course.title',
        read_only=True
    )
    days_overdue = serializers.SerializerMethodField()

    class Meta:
        model = Payment
        fields = [
            'id', 'student_course', 'student_name', 'course_title',
            'amount', 'payment_date', 'due_date', 'status', 'days_overdue',
        ]
        read_only_fields = ['id']

    def get_days_overdue(self, obj):
        if obj.status == 'pending':
            delta = timezone.now().date() - obj.due_date
            return max(delta.days, 0)
        return 0


class PaymentStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['status', 'payment_date']

    def validate_status(self, value):
        if value not in ('paid', 'pending'):
            raise serializers.ValidationError('Status must be "paid" or "pending".')
        return value
