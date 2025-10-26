from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = ['id', 'operand1', 'operand2', 'operator', 'result', 'error', 'expression']