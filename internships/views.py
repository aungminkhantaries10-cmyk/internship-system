from rest_framework import generics
from .models import InternshipRequest
from .serializers import InternshipRequestSerializer


class InternshipRequestListCreateView(generics.ListCreateAPIView):
    queryset = InternshipRequest.objects.all().order_by("-created_at")
    serializer_class = InternshipRequestSerializer


class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = InternshipRequest.objects.all()
    serializer_class = InternshipRequestSerializer
