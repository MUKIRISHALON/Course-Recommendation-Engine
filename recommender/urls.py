from django.urls import path
from . import views

app_name = "recommender"

urlpatterns = [
    # -------------------------
    # HOME + ABOUT
    # -------------------------
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),

    # -------------------------
    # AUTHENTICATION
    # -------------------------
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register_view, name="register"),

    # -------------------------
    # DASHBOARDS
    # -------------------------
    path("dashboard/student/", views.student_dashboard, name="student-dashboard"),
    path("dashboard/admin/", views.admin_dashboard, name="admin-dashboard"),

    # -------------------------
    # STUDENTS (ADMIN ONLY)
    # -------------------------
    path("students/", views.StudentList.as_view(), name="student-list"),
    path("students/create/", views.StudentCreate.as_view(), name="student-create"),
    path("students/<int:pk>/", views.student_detail, name="student-detail"),
    path("students/<int:pk>/edit/", views.StudentUpdate.as_view(), name="student-update"),
    path("students/<int:pk>/delete/", views.StudentDelete.as_view(), name="student-delete"),

    # -------------------------
    # GRADES
    # -------------------------
    path("students/<int:student_pk>/add-grade/", views.add_grade, name="add-grade"),

    # -------------------------
    # RECOMMENDATION
    # -------------------------
    path("students/<int:student_pk>/recommend/", views.recommend, name="recommend"),

    # -------------------------
    # M-PESA PAYMENT
    # -------------------------
    path("pay/", views.initiate_payment, name="initiate_payment"),
    path("callback/", views.payment_callback, name="payment_callback"),
]
