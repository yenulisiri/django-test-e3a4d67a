from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.list_url = reverse('calculation-list')
        
    def test_get_endpoint(self):
        Calculation.objects.create(operand1=5.0, operand2=3.0, operator='+')
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['operand1'], 5.0)

        calculation = Calculation.objects.create(operand1=5.0, operand2=3.0, operator='+')
        detail_url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['operand1'], 5.0)

        detail_url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        
    def test_post_endpoint(self):
        data = {'operand1': 5.0, 'operand2': 3.0, 'operator': '+'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.get().result, 8.0)

        data = {'operand1': 'abc', 'operand2': 3.0, 'operator': '+'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Calculation.objects.count(), 1)
        
    def test_put_endpoint(self):
        calculation = Calculation.objects.create(operand1=5.0, operand2=3.0, operator='+')
        detail_url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        data = {'operand1': 10.0, 'operand2': 2.0, 'operator': '*'}
        response = self.client.put(detail_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Calculation.objects.get().result, 20.0)

        detail_url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.put(detail_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_endpoint(self):
        calculation = Calculation.objects.create(operand1=5.0, operand2=3.0, operator='+')
        detail_url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

        detail_url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_sum_positive_integers(self):
        data = {'operand1': 5, 'operand2': 3, 'operator': '+'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 8.0)

    def test_sum_mixed_positive_float_negative_integer(self):
        data = {'operand1': 10.5, 'operand2': -3, 'operator': '+'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.5)

    def test_reject_missing_mandatory_input_parameter(self):
        data = {'operand1': 5, 'operator': '+'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_reject_non_numeric_input_parameter(self):
        data = {'operand1': 'hello', 'operand2': 3, 'operator': '+'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_compute_accurate_positive_difference(self):
        data = {'operand1': 10, 'operand2': 3, 'operator': '-'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.0)

    def test_compute_accurate_difference_involving_negative_numbers(self):
        data = {'operand1': 5, 'operand2': -3, 'operator': '-'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 8.0)

    def test_reject_non_numeric_input_for_minuend(self):
        data = {'operand1': "ten", 'operand2': 3, 'operator': '-'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_reject_requests_with_missing_subtrahend_parameter(self):
        data = {'operand1': 10, 'operator': '-'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_compute_product_of_two_positive_integers(self):
        data = {'operand1': 5, 'operand2': 10, 'operator': '*'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 50.0)

    def test_compute_product_with_one_zero_input(self):
        data = {'operand1': 7, 'operand2': 0, 'operator': '*'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.0)

    def test_reject_request_with_missing_required_number_parameter(self):
        data = {'operand1': 5, 'operator': '*'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_reject_request_with_non_numeric_input_for_a_parameter(self):
        data = {'operand1': 10, 'operand2': "invalid", 'operator': '*'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_compute_quotient_for_positive_integers(self):
        data = {'operand1': 10, 'operand2': 2, 'operator': '/'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

    def test_compute_quotient_for_floating_point_numbers_with_precision(self):
        data = {'operand1': 7.5, 'operand2': 2.5, 'operator': '/'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 3.0)

    def test_reject_division_by_zero_request(self):
        data = {'operand1': 10, 'operand2': 0, 'operator': '/'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['error'], 'Error: Divide by Zero')
        self.assertIsNone(response.data['result'])

    def test_reject_non_numeric_denominator_input(self):
        data = {'operand1': 10, 'operand2': "invalid", 'operator': '/'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_overflow_handling(self):
        data = {'operand1': 1e12, 'operand2': 2, 'operator': '*'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['error'], 'Overflow')
        self.assertIsNone(response.data['result'])

    def test_invalid_operator_handling(self):
        data = {'operand1': 5, 'operand2': 3, 'operator': '$'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['error'], 'Invalid operator')
        self.assertIsNone(response.data['result'])