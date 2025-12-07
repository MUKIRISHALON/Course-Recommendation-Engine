from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Student, Grade, Unit


# --------------------------------
# HOME + ABOUT
# --------------------------------

def home(request):

    tags = [
        "Time Management", "Generative AI", "Microcontrollers", "Personal Branding",
        "Artificial Intelligence Foundations", "Electrical Engineering", "Job Searching",
        "AI Productivity Tools", "Electronics", "Hiring and Interviewing",
        "Data Analysis", "Construction Management", "Career Management",
        "Spreadsheets", "Web Standards", "Programming", "Cloud Computing",
        "Cybersecurity", "Graphic Design", "Database Design"
    ]

    return render(request, "recommender/home.html", {"tags": tags})


def about(request):
    return render(request, "recommender/about.html")


# --------------------------------
# AUTHENTICATION
# --------------------------------

def login_view(request):
    form = AuthenticationForm(request, data=request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f"Welcome back, {user.username}!")
        return redirect("recommender:home")

    return render(request, "recommender/login.html", {
        "login_form": form,
        "signup_form": UserCreationForm()
    })


def register_view(request):
    form = UserCreationForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()
        messages.success(request, f"Account created for {user.username}! Please log in.")
        return redirect("recommender:login")

    return render(request, "recommender/login.html", {
        "signup_form": form,
        "login_form": AuthenticationForm()
    })


def logout_view(request):
    logout(request)
    messages.info(request, "You have logged out.")
    return redirect("recommender:login")


# --------------------------------
# STUDENT CRUD (CLASS-BASED)
# --------------------------------

class StudentList(ListView):
    model = Student
    template_name = "recommender/student_list.html"
    context_object_name = "students"


class StudentCreate(CreateView):
    model = Student
    fields = ["name", "course", "year"]
    template_name = "recommender/student_form.html"
    success_url = reverse_lazy("recommender:student-list")


def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    grades = Grade.objects.filter(student=student)

    return render(request, "recommender/student_detail.html", {
        "student": student,
        "grades": grades
    })


class StudentUpdate(UpdateView):
    model = Student
    fields = ["name", "course", "year"]
    template_name = "recommender/student_form.html"
    success_url = reverse_lazy("recommender:student-list")


class StudentDelete(DeleteView):
    model = Student
    template_name = "recommender/student_confirm_delete.html"
    success_url = reverse_lazy("recommender:student-list")


# --------------------------------
# GRADES + RECOMMENDATION
# --------------------------------

def add_grade(request, student_pk):
    student = get_object_or_404(Student, pk=student_pk)
    units = Unit.objects.all()

    if request.method == "POST":
        unit_id = request.POST.get("unit")
        grade_value = request.POST.get("grade")

        Grade.objects.create(
            student=student,
            unit_id=unit_id,
            grade=grade_value
        )

        messages.success(request, "Grade added successfully!")
        return redirect("recommender:student-detail", pk=student.pk)

    return render(request, "recommender/add_grade.html", {
        "student": student,
        "units": units
    })


def recommend(request, student_pk):
    student = get_object_or_404(Student, pk=student_pk)
    grades = Grade.objects.filter(student=student)

    recommended_units = Unit.objects.all()[:3]  # placeholder logic

    return render(request, "recommender/recommendation.html", {
        "student": student,
        "recommended_units": recommended_units
    })
