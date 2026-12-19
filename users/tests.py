from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from users.models import Payment
from lms.models import Course, Lesson

User = get_user_model()


class UserAndPaymentTestCase(TestCase):
    def setUp(self):
        self.user1 = User(email='user1@example.com')
        self.user1.set_password('password123')
        self.user1.save()

        self.user2 = User(email='user2@example.com')
        self.user2.set_password('password123')
        self.user2.save()

        self.course = Course.objects.create(
            title='Курс', description='Описание', owner=self.user1
        )
        self.lesson = Lesson.objects.create(
            title='Урок', description='Описание',
            course=self.course, owner=self.user1
        )

        self.payment1 = Payment.objects.create(
            user=self.user1,
            payment_date='2024-01-01',
            course=self.course,
            amount='1000.00',
            payment_method='cash',
        )
        self.payment2 = Payment.objects.create(
            user=self.user1,
            payment_date='2024-02-01',
            lesson=self.lesson,
            amount='500.00',
            payment_method='transfer',
        )

        self.client = APIClient()

    #jwt
    def test_token_obtain(self):
        response = self.client.post('/users/token/', {
            'email': 'user1@example.com',
            'password': 'password123',
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_token_obtain_invalid(self):
        response = self.client.post('/users/token/', {
            'email': 'user1@example.com',
            'password': 'wrong',
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_token_refresh(self):
        refresh = RefreshToken.for_user(self.user1)
        response = self.client.post('/users/token/refresh/', {'refresh': str(refresh)})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    #регистрация
    def test_register_success(self):
        response = self.client.post('/users/', {
            'email': 'new@example.com',
            'password': 'password123',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email='new@example.com').exists())

    def test_register_duplicate_email(self):
        response = self.client.post('/users/', {
            'email': 'user1@example.com',
            'password': 'password123',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    #профиль
    def test_profile_own_full(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.get(f'/users/{self.user1.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('payments', response.data)

    def test_profile_other_public(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.get(f'/users/{self.user1.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotIn('payments', response.data)
        self.assertNotIn('last_name', response.data)

    def test_profile_update_own(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.patch(f'/users/{self.user1.id}/', {'first_name': 'Иван'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_profile_update_other_forbidden(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.patch(f'/users/{self.user1.id}/', {'first_name': 'Хакер'})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_profile_delete_own(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.delete(f'/users/{self.user2.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_profile_delete_other_forbidden(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.delete(f'/users/{self.user1.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    #платежи
    def test_payments_list(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.get('/users/payments/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_payments_filter_course(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.get(f'/users/payments/?course={self.course.id}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data['results'] if 'results' in response.data else response.data
        self.assertEqual(len(results), 1)

    def test_payments_filter_lesson(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.get(f'/users/payments/?lesson={self.lesson.id}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data['results'] if 'results' in response.data else response.data
        self.assertEqual(len(results), 1)

    def test_payments_filter_method(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.get('/users/payments/?payment_method=cash')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data['results'] if 'results' in response.data else response.data
        self.assertEqual(len(results), 1)

    def test_payments_ordering(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.get('/users/payments/?ordering=payment_date')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data['results'] if 'results' in response.data else response.data
        self.assertEqual(results[0]['payment_date'], '2024-01-01')

    def test_payments_unauthorized(self):
        response = self.client.get('/users/payments/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
