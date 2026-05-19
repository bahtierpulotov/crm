"""Grades app models: DailyGrade, WeeklyExam, WeeklySummary"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import CheckConstraint, Q
from apps.courses.models import StudentCourse


class DailyGrade(models.Model):
    ATTENDANCE_CHOICES = [
        (0, 'Absent'),
        (1, 'Present'),
    ]

    student_course = models.ForeignKey(
        StudentCourse,
        on_delete=models.CASCADE,
        related_name='daily_grades'
    )
    date = models.DateField()
    attendance_score = models.SmallIntegerField(
        default=0,
        choices=ATTENDANCE_CHOICES
    )
    homework_score = models.SmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)]
    )
    bonus_score = models.SmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(10)]
    )
    teacher_note = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Daily Grade'
        verbose_name_plural = 'Daily Grades'
        unique_together = ['student_course', 'date']
        constraints = [
            CheckConstraint(
                check=Q(homework_score__gte=0) & Q(homework_score__lte=5),
                name='homework_score_range'
            ),
            CheckConstraint(
                check=Q(bonus_score__gte=0) & Q(bonus_score__lte=10),
                name='bonus_score_range'
            ),
        ]

    def __str__(self):
        return f'{self.student_course} | {self.date} | {self.daily_total}'

    @property
    def daily_total(self):
        return self.attendance_score + self.homework_score


class WeeklyExam(models.Model):
    student_course = models.ForeignKey(
        StudentCourse,
        on_delete=models.CASCADE,
        related_name='weekly_exams'
    )
    week_number = models.PositiveSmallIntegerField()
    exam_score = models.SmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(70)]
    )
    exam_date = models.DateField()
    exam_topic = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = 'Weekly Exam'
        verbose_name_plural = 'Weekly Exams'
        unique_together = ['student_course', 'week_number']
        constraints = [
            CheckConstraint(
                check=Q(exam_score__gte=0) & Q(exam_score__lte=70),
                name='exam_score_range'
            ),
        ]

    def __str__(self):
        return f'{self.student_course} | Week {self.week_number} | {self.exam_score}'


class WeeklySummary(models.Model):
    GRADE_CHOICES = [
        ('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('F', 'F'),
    ]

    student_course = models.ForeignKey(
        StudentCourse,
        on_delete=models.CASCADE,
        related_name='weekly_summaries'
    )
    week_number = models.PositiveSmallIntegerField()
    total_daily_score = models.SmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(30)]
    )
    total_exam_score = models.SmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(70)]
    )
    total_bonus_weekly = models.SmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(10)]
    )
    final_weekly_score = models.SmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    grade_letter = models.CharField(max_length=2, blank=True, choices=GRADE_CHOICES)
    calculated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Weekly Summary'
        verbose_name_plural = 'Weekly Summaries'
        unique_together = ['student_course', 'week_number']
        ordering = ['week_number']

    def __str__(self):
        return f'{self.student_course} | Week {self.week_number} | {self.grade_letter} ({self.final_weekly_score})'

    @staticmethod
    def compute_grade_letter(score):
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        return 'F'
