from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status

from lms.models import Course, Lesson
from users.models import Payment

User = get_user_model()


class LessonCRUDTestCase(TestCase):
    def setUp(self):
        self.owner = User(email='owner@example.com')
        self.owner.set_password('password123')
        self.owner.save()

        self.other = User(email='other@example.com')
        self.other.set_password('password123')
        self.other.save()

        self.moderator = User(email='moder@example.com')
        self.moderator.set_password('password123')
        self.moderator.save()

        # создаём группу модераторов и добавляем в неё пользователя
        from django.contrib.auth.models import Group
        moders_group, _ = Group.objects.get_or_create(name='Moders')
        self.moderator.groups.add(moders_group)

        # создаём курс и урок
        self.course = Course.objects.create(
            title='Тестовый курс',
            description='Описание',
            owner=self.owner
        )
        self.lesson = Lesson.objects.create(
            title='Тестовый урок',
            description='Описание урока',
            course=self.course,
            owner=self.owner
        )

        self.client = APIClient()

    def test_list_lessons_owner(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.get('/lms/lessons/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # владелец видит свой урок
        results = response.data['results'] if 'results' in response.data else response.data
        self.assertEqual(len(results), 1)

    def test_list_lessons_moderator(self):
        self.client.force_authenticate(user=self.moderator)
        response = self.client.get('/lms/lessons/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # модератор видит все уроки
        results = response.data['results'] if 'results' in response.data else response.data
        self.assertEqual(len(results), 1)

    def test_list_lessons_other_user_sees_nothing(self):
        self.client.force_authenticate(user=self.other)
        response = self.client.get('/lms/lessons/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data['results'] if 'results' in response.data else response.data
        self.assertEqual(len(results), 0)

    def test_retrieve_lesson_owner(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.get(f'/lms/lessons/{self.lesson.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_retrieve_lesson_moderator(self):
        self.client.force_authenticate(user=self.moderator)
        response = self.client.get(f'/lms/lessons/{self.lesson.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_retrieve_lesson_other_user_forbidden(self):
        self.client.force_authenticate(user=self.other)
        response = self.client.get(f'/lms/lessons/{self.lesson.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_lesson_owner(self):
        self.client.force_authenticate(user=self.owner)
        data = {
            'title': 'Новый урок',
            'description': 'Описание',
            'course': self.course.id,
        }
        response = self.client.post('/lms/lessons/create/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_lesson_moderator_forbidden(self):
        self.client.force_authenticate(user=self.moderator)
        data = {
            'title': 'Новый урок',
            'description': 'Описание',
            'course': self.course.id,
        }
        response = self.client.post('/lms/lessons/create/', data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_lesson_owner(self):
        self.client.force_authenticate(user=self.owner)
        data = {'title': 'Обновлённый урок'}
        response = self.client.patch(f'/lms/lessons/{self.lesson.id}/update/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_lesson_moderator(self):
        self.client.force_authenticate(user=self.moderator)
        data = {'title': 'Обновлённый модератором'}
        response = self.client.patch(f'/lms/lessons/{self.lesson.id}/update/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_lesson_other_user_forbidden(self):
        self.client.force_authenticate(user=self.other)
        data = {'title': 'Обновлённый чужим'}
        response = self.client.patch(f'/lms/lessons/{self.lesson.id}/update/', data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_lesson_owner(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.delete(f'/lms/lessons/{self.lesson.id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_delete_lesson_moderator_forbidden(self):
        self.client.force_authenticate(user=self.moderator)
        response = self.client.delete(f'/lms/lessons/{self.lesson.id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_lesson_other_user_forbidden(self):
        self.client.force_authenticate(user=self.other)
        response = self.client.delete(f'/lms/lessons/{self.lesson.id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class SubscriptionTestCase(TestCase):
    def setUp(self):
        self.user = User(email='subuser@example.com')
        self.user.set_password('password123')
        self.user.save()

        self.course = Course.objects.create(
            title='Курс для подписки',
            description='Описание',
            owner=self.user
        )
        self.client = APIClient()

    def test_subscribe_added(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/lms/subscribe/', {'course_id': self.course.id})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'подписка добавлена')
        self.assertTrue(
            Course.objects.get(id=self.course.id).subscriptions.filter(user=self.user).exists()
        )

    def test_subscribe_removed(self):
        from lms.models import Subscription
        Subscription.objects.create(user=self.user, course=self.course)

        self.client.force_authenticate(user=self.user)
        response = self.client.post('/lms/subscribe/', {'course_id': self.course.id})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'подписка удалена')
        self.assertFalse(
            Subscription.objects.filter(user=self.user, course=self.course).exists()
        )

    def test_subscribe_without_auth(self):
        response = self.client.post('/lms/subscribe/', {'course_id': self.course.id})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_course_shows_is_subscribed(self):
        from lms.models import Subscription
        Subscription.objects.create(user=self.user, course=self.course)

        self.client.force_authenticate(user=self.user)
        response = self.client.get(f'/lms/{self.course.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['is_subscribed'])


class CourseCRUDTestCase(TestCase):
    def setUp(self):
        self.owner = User(email='owner_course@example.com')
        self.owner.set_password('password123')
        self.owner.save()

        self.other = User(email='other_course@example.com')
        self.other.set_password('password123')
        self.other.save()

        self.course = Course.objects.create(
            title='Курс', description='Описание', owner=self.owner
        )
        self.client = APIClient()

    def test_course_list_owner(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.get('/lms/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_course_create_owner(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.post('/lms/', {'title': 'Новый', 'description': 'Описание'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_course_update_owner(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.patch(f'/lms/{self.course.id}/', {'title': 'Обновлённый'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_course_delete_owner(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.delete(f'/lms/{self.course.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
