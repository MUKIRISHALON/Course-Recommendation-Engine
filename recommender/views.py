from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from .forms import SignupForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json
from datetime import datetime

from .models import Student, Grade, Unit
from .mpesa import stk_push



# -----------------------------
# HOME + ABOUT
# -----------------------------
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

#def member register

def member_login(request):
    if request.method == "POST":
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.is_staff or user.is_superuser:
                return redirect('admin_dashboard')
            return redirect('member_dashboard')
        else:
            return render(request, 'course_rec_system/recommender/login.html', {'error': 'Invalid credentials'})
    return render(request, 'course_rec_system/recommender/login.html')
# -----------------------------
# AUTHENTICATION
# -----------------------------
def login_view(request):
    form = AuthenticationForm(request, data=request.POST or None)
    # Add Bootstrap classes and placeholders to make inputs centered and styled
    try:
        form.fields['username'].widget.attrs.update({
            'class': 'form-control w-75 mx-auto text-center',
            'placeholder': 'Username'
        })
        form.fields['password'].widget.attrs.update({
            'class': 'form-control w-75 mx-auto text-center',
            'placeholder': 'Password'
        })
    except Exception:
        pass
    if request.method == "POST":
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")

            # Redirect based on role
            if user.is_superuser:
                return redirect("recommender:admin-dashboard")
            else:
                return redirect("recommender:student-dashboard")
        else:
            # Invalid login -> redirect user to registration page with message
            messages.warning(request, "Login failed. If you don't have an account, please register.")
            return redirect("recommender:register")

    return render(request, "recommender/login.html", {
        "login_form": form
    })


def register_view(request):
    form = SignupForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.email = form.cleaned_data.get("email", "")
        user.save()

        admission_number = form.cleaned_data.get("admission_number", "")

        # Create a linked Student record
        try:
            Student.objects.create(
                user=user,
                name=user.username,
                admission_number=admission_number or None
            )
        except Exception:
            pass

        messages.success(request, f"Account created for {user.username}! Please log in.")
        return redirect("recommender:login")

    return render(request, "recommender/register.html", {
        "signup_form": form,
        "login_form": AuthenticationForm()
    })


def logout_view(request):
    logout(request)
    messages.info(request, "You have logged out.")
    return redirect("recommender:login")


# -----------------------------
# DASHBOARDS
# -----------------------------
@login_required
def student_dashboard(request):
    if request.user.is_superuser:
        return redirect("recommender:admin-dashboard")

    student = getattr(request.user, 'student', None)
    grades = Grade.objects.filter(student=student)
    recommended_units = Unit.objects.all()[:3]

    return render(request, "recommender/student_dashboard.html", {
        "student": student,
        "grades": grades,
        "recommended_units": recommended_units
    })


def is_admin(user):
    return user.is_superuser


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    students = Student.objects.all()
    return render(request, "recommender/admin_dashboard.html", {
        "students": students
    })


# -----------------------------
# STUDENT CRUD
# -----------------------------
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


# -----------------------------
# GRADES + RECOMMENDATION
# -----------------------------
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
    recommended_units = Unit.objects.all()[:3]

    return render(request, "recommender/recommendation.html", {
        "student": student,
        "recommended_units": recommended_units
    })


# -----------------------------
# M-PESA PAYMENT SYSTEM
# -----------------------------
def initiate_payment(request):
    if request.method == "POST":
        phone = request.POST.get("phone")
        amount = request.POST.get("amount")

        # Validate phone number
        if not phone.startswith("254") or len(phone) != 12:
            return render(request, "recommender/payment_error.html", {
                "error": "Invalid phone number format. Use 2547XXXXXXXX"
            })

        try:
            response = stk_push(phone, amount)
        except Exception as e:
            return render(request, "recommender/payment_error.html", {
                "error": f"Daraja Error: {str(e)}"
            })

        if response.get("ResponseCode") != "0":
            return render(request, "recommender/payment_error.html", {
                "error": response.get("errorMessage", "Failed to initiate payment")
            })

        checkout_id = response.get("CheckoutRequestID")

        return render(request, "recommender/payment_success.html", {
            "checkout_request_id": checkout_id,
            "amount": amount,
            "phone": phone,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    return render(request, "recommender/payment.html")


@csrf_exempt
def payment_callback(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))

        stk_callback = data.get("Body", {}).get("stkCallback", {})
        result_code = stk_callback.get("ResultCode")
        result_desc = stk_callback.get("ResultDesc")
        metadata = stk_callback.get("CallbackMetadata", {}).get("Item", [])

        amount = mpesa_receipt = phone = None

        for item in metadata:
            if item["Name"] == "Amount":
                amount = item["Value"]
            elif item["Name"] == "MpesaReceiptNumber":
                mpesa_receipt = item["Value"]
            elif item["Name"] == "PhoneNumber":
                phone = item["Value"]

        # Optional: save payment to DB

        return JsonResponse({"ResultCode": 0, "ResultDesc": "Callback Received"})

    return JsonResponse({"error": "Invalid request method"}, status=400)
