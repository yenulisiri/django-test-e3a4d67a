from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculation_data = {
            'operand1': 5.0,
            'operand2': 3.0,
            'operator': '+'
        }
        self.calculation = Calculation.objects.create(
            operand1=5.0,
            operand2=3.0,
            operator='+'
        )
        
    def test_serializer_valid_data(self):
        serializer = CalculationSerializer(data=self.calculation_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.operand1, 5.0)
        self.assertEqual(calculation.operand2, 3.0)
        self.assertEqual(calculation.operator, '+')
        self.assertEqual(calculation.result, 8.0)
        
    def test_serializer_invalid_data(self):
        invalid_data = {
            'operand1': 'abc',
            'operand2': 3.0,
            'operator': '+'
        }
        serializer = CalculationSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('operand1', serializer.errors)