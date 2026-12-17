from django import forms
from django.contrib.auth.password_validation import validate_password

from accounts.models import User
from .models import Course, Enrollment, Payment

from .models import Course, Enrollment, Lesson, Payment

class BootstrapMixin:
    """Adds Bootstrap classes to every field."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            css = 'form-select' if isinstance(f.widget, forms.Select) else 'form-control'
            f.widget.attrs['class'] = css


class PersonForm(BootstrapMixin, forms.ModelForm):
    role = None  # set in subclasses
    password = forms.CharField(
        widget=forms.PasswordInput(render_value=False), required=False,
        help_text="Required for new users. When editing, leave blank to keep the old password.")

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'phone', 'address']
        widgets = {'address': forms.Textarea(attrs={'rows': 2})}

    def clean_password(self):
        pw = self.cleaned_data.get('password')
        if not self.instance.pk and not pw:
            raise forms.ValidationError('Password is required for a new user.')
        if pw:
            validate_password(pw)
        return pw

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = self.role
        if self.cleaned_data.get('password'):
            user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class StudentForm(PersonForm):
    role = 'student'


class TeacherForm(PersonForm):
    role = 'teacher'


class CourseForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Course
        fields = ['name', 'total_days', 'fee']


class EnrollmentForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ['student', 'teacher', 'course', 'start_date', 'status']
        widgets = {'start_date': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'})}


class PaymentForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['amount', 'date', 'mode', 'note']
        widgets = {'date': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'})} 

class LessonForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['date', 'topic', 'notes']
        widgets = {
            'date': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }