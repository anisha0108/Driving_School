from datetime import date

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from accounts.views import role_required
from .forms import LessonForm
from .models import Attendance, Enrollment


def _parse_day(value):
    """Read a date from the URL/form. Fall back to today. Never allow future dates."""
    today = timezone.localdate()
    try:
        day = date.fromisoformat(value) if value else today
    except ValueError:
        day = today
    return min(day, today)


@role_required('teacher')
def attendance_mark(request):
    day = _parse_day(request.POST.get('date') or request.GET.get('date'))
    enrollments = request.user.assigned_students.filter(
        status='active').select_related('student', 'course')

    if request.method == 'POST':
        for e in enrollments:
            status = request.POST.get(f'status_{e.pk}')
            if status in ('present', 'absent'):
                Attendance.objects.update_or_create(
                    enrollment=e, date=day,
                    defaults={'status': status, 'marked_by': request.user})
        messages.success(request, f'Attendance saved for {day:%d %b %Y}.')
        return redirect(f"{reverse('attendance_mark')}?date={day.isoformat()}")

    existing = {a.enrollment_id: a.status
                for a in Attendance.objects.filter(enrollment__in=enrollments, date=day)}
    rows = [{'e': e, 'status': existing.get(e.pk, '')} for e in enrollments]
    return render(request, 'teacher/attendance.html', {
        'rows': rows, 'day': day, 'today': timezone.localdate()})


@role_required('teacher')
def lesson_list(request, enrollment_id):
    # Only the assigned teacher can open this student's lessons
    enrollment = get_object_or_404(
        Enrollment, pk=enrollment_id, teacher=request.user)
    form = LessonForm(request.POST or None,
                      initial={'date': timezone.localdate()})
    if request.method == 'POST' and form.is_valid():
        lesson = form.save(commit=False)
        lesson.enrollment = enrollment
        lesson.save()
        messages.success(request, 'Lesson note saved.')
        return redirect('lesson_list', enrollment_id=enrollment.pk)
    return render(request, 'teacher/lessons.html', {
        'enrollment': enrollment, 'form': form,
        'lessons': enrollment.lessons.all()})