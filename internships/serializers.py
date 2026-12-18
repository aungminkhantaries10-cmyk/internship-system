from rest_framework import serializers
from .models import InternshipRequest


class InternshipRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = InternshipRequest
        fields = "__all__"
