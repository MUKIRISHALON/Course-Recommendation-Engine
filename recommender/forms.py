from django import forms
from .models import Student, Grade

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["name", "course", "year"]


class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ["unit", "grade"]
