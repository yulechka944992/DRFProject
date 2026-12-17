from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from lms.models import Course, Lesson
from users.models import Payment

User = get_user_model()


class Command(BaseCommand):
    help = "Создает тестовые платежи"

    def handle(self, *args, **kwargs):
        self.stdout.write("Начинаем создание тестовых данных...")

        user, created = User.objects.get_or_create(email="testuser@example.com")
        if created:
            user.set_password("testpassword123")
            user.save()
            self.stdout.write(
                self.style.SUCCESS("Создан новый пользователь testuser@example.com")
            )

        course, _ = Course.objects.get_or_create(
            title="Английский язык", defaults={"description": "Английский язык с нуля"}
        )

        lesson, _ = Lesson.objects.get_or_create(
            title="Введение",
            defaults={
                "description": "Урок №1. Введение в обучение. Правила",
                "course": course,
            },
        )

        payment_course, created_c = Payment.objects.get_or_create(
            user=user,
            course=course,
            amount=50000.00,
            defaults={
                "payment_date": timezone.now().date(),
                "payment_method": "transfer",
            },
        )

        payment_lesson, created_l = Payment.objects.get_or_create(
            user=user,
            lesson=lesson,
            amount=1500.00,
            defaults={"payment_date": timezone.now().date(), "payment_method": "cash"},
        )

        if created_c or created_l:
            self.stdout.write(self.style.SUCCESS("Тестовые платежи успешно добавлены!"))
        else:
            self.stdout.write(
                self.style.WARNING("Тестовые платежи уже существуют в базе.")
            )
