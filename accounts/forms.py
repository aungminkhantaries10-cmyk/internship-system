from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group
from .models import CustomUser
from internships.models import InternshipRequest


class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ("username", "email", "student_id", "faculty")

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            student_group, _ = Group.objects.get_or_create(name="Student")
            user.groups.add(student_group)
        return user


class InternshipRequestForm(forms.ModelForm):
    class Meta:
        model = InternshipRequest
        fields = ("company_name", "position")