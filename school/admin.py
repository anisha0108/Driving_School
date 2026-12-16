from django.contrib import admin
from .models import Course, Enrollment, Attendance, Lesson, Payment


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'total_days', 'fee')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'teacher', 'course', 'start_date', 'status',
                    'total_paid', 'pending_amount', 'days_remaining')
    list_filter = ('status', 'teacher', 'course')
    search_fields = ('student__first_name', 'student__last_name', 'student__phone')
    inlines = [PaymentInline]


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('enrollment', 'date', 'status', 'marked_by')
    list_filter = ('status', 'date')


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('enrollment', 'date', 'topic')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('enrollment', 'amount', 'date', 'mode')
    list_filter = ('mode', 'date')