from django.contrib import admin
from .models import Course, Unit, Student, Grade

admin.site.register(Course)
admin.site.register(Unit)
admin.site.register(Student)
admin.site.register(Grade)
