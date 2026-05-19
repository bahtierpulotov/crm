from django.db import models
from apps.courses.models import StudentCourse


class Payment(models.Model):
    STATUS_CHOICES = [
        ('paid', 'Paid'),
        ('pending', 'Pending'),
    ]

    student_course = models.ForeignKey(
        StudentCourse,
        on_delete=models.CASCADE,
        related_name='payments'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField(null=True, blank=True)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    class Meta:
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'
        ordering = ['due_date']

    def __str__(self):
        return (
            f'{self.student_course.student.user.full_name} | '
            f'{self.student_course.course.title} | '
            f'{self.amount} | {self.status}'
        )
