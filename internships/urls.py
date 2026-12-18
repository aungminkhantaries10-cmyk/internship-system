from django.urls import path
from .views import InternshipRequestDetailView, InternshipRequestListCreateView

urlpatterns = [
    path("internships/", InternshipRequestListCreateView.as_view(), name="internship-list-create"),
    path("internships/<int:pk>/", InternshipRequestDetailView.as_view(), name="internship-detail"),
]
