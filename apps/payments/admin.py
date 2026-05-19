from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('student_course', 'amount', 'due_date', 'payment_date', 'status')
    list_filter = ('status',)
    search_fields = (
        'student_course__student__user__full_name',
        'student_course__course__title'
    )
    date_hierarchy = 'due_date'
    actions = ['mark_as_paid']

    @admin.action(description='Mark selected payments as paid')
    def mark_as_paid(self, request, queryset):
        from django.utils import timezone
        queryset.update(status='paid', payment_date=timezone.now().date())
        self.message_user(request, 'Selected payments marked as paid.')
