from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import User
from accounts.views import role_required
from .forms import (CourseForm, EnrollmentForm, PaymentForm,
                    StudentForm, TeacherForm)
from .models import Course, Enrollment


def _form_view(request, form_class, title, back, instance=None, initial=None):
    form = form_class(request.POST or None, instance=instance, initial=initial)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Saved successfully.')
        return redirect(back)
    return render(request, 'manage/form.html',
                  {'form': form, 'title': title, 'back': back})


# ---------- Students ----------
@role_required('admin')
def student_list(request):
    people = User.objects.filter(role='student').order_by('first_name')
    return render(request, 'manage/people_list.html', {
        'people': people, 'title': 'Students',
        'add_url': 'student_add', 'edit_url': 'student_edit'})


@role_required('admin')
def student_add(request):
    return _form_view(request, StudentForm, 'Add Student', 'student_list')


@role_required('admin')
def student_edit(request, pk):
    obj = get_object_or_404(User, pk=pk, role='student')
    return _form_view(request, StudentForm, 'Edit Student', 'student_list', obj)


# ---------- Teachers ----------
@role_required('admin')
def teacher_list(request):
    people = User.objects.filter(role='teacher').order_by('first_name')
    return render(request, 'manage/people_list.html', {
        'people': people, 'title': 'Teachers',
        'add_url': 'teacher_add', 'edit_url': 'teacher_edit'})


@role_required('admin')
def teacher_add(request):
    return _form_view(request, TeacherForm, 'Add Teacher', 'teacher_list')


@role_required('admin')
def teacher_edit(request, pk):
    obj = get_object_or_404(User, pk=pk, role='teacher')
    return _form_view(request, TeacherForm, 'Edit Teacher', 'teacher_list', obj)


# ---------- Courses ----------
@role_required('admin')
def course_list(request):
    return render(request, 'manage/course_list.html',
                  {'courses': Course.objects.all()})


@role_required('admin')
def course_add(request):
    return _form_view(request, CourseForm, 'Add Course', 'course_list')


@role_required('admin')
def course_edit(request, pk):
    obj = get_object_or_404(Course, pk=pk)
    return _form_view(request, CourseForm, 'Edit Course', 'course_list', obj)


# ---------- Enrollments (assign teacher) ----------
@role_required('admin')
def enrollment_list(request):
    enrollments = Enrollment.objects.select_related(
        'student', 'teacher', 'course').order_by('-start_date')
    return render(request, 'manage/enrollment_list.html',
                  {'enrollments': enrollments})


@role_required('admin')
def enrollment_add(request):
    return _form_view(request, EnrollmentForm, 'New Enrollment', 'enrollment_list')


@role_required('admin')
def enrollment_edit(request, pk):
    obj = get_object_or_404(Enrollment, pk=pk)
    return _form_view(request, EnrollmentForm, 'Edit Enrollment / Assign Teacher',
                      'enrollment_list', obj)


# ---------- Payments ----------
@role_required('admin')
def payment_add(request, enrollment_id):
    enrollment = get_object_or_404(Enrollment, pk=enrollment_id)
    form = PaymentForm(request.POST or None,
                       initial={'date': timezone.localdate()})
    if request.method == 'POST' and form.is_valid():
        payment = form.save(commit=False)
        payment.enrollment = enrollment
        payment.save()
        messages.success(request, f'Payment of ₹{payment.amount} recorded.')
        return redirect('enrollment_list')
    return render(request, 'manage/form.html', {
        'form': form, 'back': 'enrollment_list',
        'title': f'Add Payment: {enrollment.student} (pending ₹{enrollment.pending_amount()})'})