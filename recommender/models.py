from django.db import models
from django.contrib.auth.models import User

# -------------------------
# GRADE CHOICES
# -------------------------
GRADE_CHOICES = [
    ("A", "A"),
    ("B", "B"),
    ("C", "C"),
    ("D", "D"),
    ("F", "F"),
]

# -------------------------
# COURSES
# -------------------------
class Course(models.Model):
    name = models.CharField(max_length=150)

    def __str__(self):
        return self.name

# -------------------------
# UNITS
# -------------------------
class Unit(models.Model):
    code = models.CharField(max_length=20)
    title = models.CharField(max_length=200)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="units")
    description = models.TextField(blank=True, null=True)  # Optional description for dashboard

    def __str__(self):
        return f"{self.code} - {self.title}"

# -------------------------
# STUDENTS
# -------------------------
class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student", null=True, blank=True)
    name = models.CharField(max_length=150)
    admission_number = models.CharField(max_length=50, null=True, blank=True)
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True, related_name="students")
    year = models.IntegerField(default=1)

    def __str__(self):
        return self.name

    # Optional helper to get grades easily
    def get_grades(self):
        return self.grades.all()

# -------------------------
# GRADES
# -------------------------
class Grade(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="grades")
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE)
    grade = models.CharField(max_length=2, choices=GRADE_CHOICES)

    class Meta:
        unique_together = ("student", "unit")

    def passed(self):
        return self.grade in ("A", "B", "C")

    def __str__(self):
        return f"{self.student.name} - {self.unit.code}: {self.grade}"
