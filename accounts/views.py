from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render

from accounts.models import User
from school.models import Enrollment


def role_required(*roles):
    """Allow only users whose role is in `roles`."""
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if request.user.role not in roles:
                raise PermissionDenied   # shows 403 Forbidden
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


@login_required
def dashboard_redirect(request):
    """After login, send each role to its own dashboard."""
    return redirect(f'{request.user.role}_dashboard')


@role_required('admin')
def admin_dashboard(request):
    active = Enrollment.objects.filter(status='active').select_related(
        'student', 'teacher', 'course')
    context = {
        'total_students': User.objects.filter(role='student').count(),
        'total_teachers': User.objects.filter(role='teacher').count(),
        'active_count': active.count(),
        'total_pending': sum(e.pending_amount() for e in active),
        'enrollments': active,
    }
    return render(request, 'admin_dashboard.html', context)


@role_required('teacher')
def teacher_dashboard(request):
    enrollments = request.user.assigned_students.filter(
        status='active').select_related('student', 'course')
    return render(request, 'teacher_dashboard.html', {'enrollments': enrollments})


@role_required('student')
def student_dashboard(request):
    enrollments = request.user.enrollments.select_related('course', 'teacher')
    return render(request, 'student_dashboard.html', {'enrollments': enrollments})