from django import forms
from .models import Student, Grade
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class SignupForm(UserCreationForm):
    email = forms.EmailField(required=False, widget=forms.EmailInput())
    admission_number = forms.CharField(required=False, max_length=50)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Apply Bootstrap classes to widgets for consistent styling
        placeholders = {
            "username": "Choose a username",
            "email": "you@example.com",
            "password1": "Create password",
            "password2": "Confirm password",
            "admission_number": "e.g. ADM2023001",
        }

        for name, field in self.fields.items():
            css = field.widget.attrs.get("class", "")
            attrs = {"class": (css + " form-control").strip()}
            if name in placeholders:
                attrs["placeholder"] = placeholders[name]
            # For password fields encourage browser autocomplete behavior
            if name in ("password1", "password2"):
                attrs.setdefault("autocomplete", "new-password")
            field.widget.attrs.update(attrs)

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["name", "course", "year"]


class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ["unit", "grade"]
