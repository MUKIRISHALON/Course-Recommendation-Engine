from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Admin panel
    path("admin/", admin.site.urls),

    # Recommender app URLs (homepage, students, grades, authentication)
    path("", include("recommender.urls")),
]
