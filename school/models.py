from django.conf import settings
from django.db import models


class Course(models.Model):
    name = models.CharField(max_length=100)          # e.g. "Car - 30 Days"
    total_days = models.PositiveIntegerField()
    fee = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.name} ({self.total_days} days, ₹{self.fee})"


class Enrollment(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='enrollments', limit_choices_to={'role': 'student'})
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='assigned_students', limit_choices_to={'role': 'teacher'})
    course = models.ForeignKey(Course, on_delete=models.PROTECT)
    start_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')

    def total_paid(self):
        return sum(p.amount for p in self.payments.all())

    def pending_amount(self):
        return self.course.fee - self.total_paid()

    def days_present(self):
        return self.attendance.filter(status='present').count()

    def days_remaining(self):
        return max(self.course.total_days - self.days_present(), 0)

    def __str__(self):
        return f"{self.student} - {self.course.name}"


class Attendance(models.Model):
    STATUS_CHOICES = [('present', 'Present'), ('absent', 'Absent')]
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='attendance')
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='present')
    marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='marked_attendance')

    class Meta:
        unique_together = ('enrollment', 'date')   # one record per student per day
        ordering = ['-date']

    def __str__(self):
        return f"{self.enrollment.student} - {self.date} - {self.status}"


class Lesson(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='lessons')
    date = models.DateField()
    topic = models.CharField(max_length=200)         # e.g. "Clutch control"
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.date} - {self.topic}"


class Payment(models.Model):
    MODE_CHOICES = [('cash', 'Cash'), ('upi', 'UPI'), ('card', 'Card'), ('bank', 'Bank Transfer')]
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField()
    mode = models.CharField(max_length=10, choices=MODE_CHOICES, default='cash')
    note = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"₹{self.amount} on {self.date}"