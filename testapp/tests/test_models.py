from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_model_creation(self):
        calculation = Calculation.objects.create(
            operand1=5.0,
            operand2=3.0,
            operator='+'
        )
        self.assertEqual(calculation.operand1, 5.0)
        self.assertEqual(calculation.operand2, 3.0)
        self.assertEqual(calculation.operator, '+')
        self.assertEqual(calculation.result, 8.0)
        self.assertEqual(calculation.expression, '5.0+3.0')
        self.assertIsNone(calculation.error)
    
    def test_model_validation(self):
        calculation = Calculation(
            operand1=5.0,
            operand2=3.0,
            operator='$'  # Invalid operator
        )
        calculation.save()
        self.assertEqual(calculation.error, 'Invalid operator')
        self.assertIsNone(calculation.result)
        
    def test_model_methods(self):
        calculation = Calculation(
            operand1=10.0,
            operand2=2.0,
            operator='/'
        )
        calculation.save()
        self.assertEqual(str(calculation), '10.0 / 2.0 = 5.0')

        calculation = Calculation(
            operand1=10.0,
            operand2=0.0,
            operator='/'
        )
        calculation.save()
        self.assertEqual(calculation.error, 'Error: Divide by Zero')
        self.assertIsNone(calculation.result)

        calculation = Calculation(
            operand1=1e12,
            operand2=2.0,
            operator='*'
        )
        calculation.save()
        self.assertEqual(calculation.error, 'Overflow')
        self.assertIsNone(calculation.result)