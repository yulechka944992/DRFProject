# LMS Project

Django-проект с REST API для управления курсами и уроками.

## Установка

```
pip install django djangorestframework pillow
```
## Запуск
```
python manage.py migrate
python manage.py runserver
```

## Структура проекта
- users — кастомная модель пользователя (авторизация по email)

- lms — модели курсов и уроков + API

## Модели

User (приложение users) — наследуется от AbstractUser, авторизация по email, дополнительные поля: phone, city, avatar.

Course (приложение lms): title, preview, description.

Lesson (приложение lms): title, description, preview, video_url, course (FK на Course).

### Примечание

На данном этапе проект без авторизации — все эндпоинты открыты для тестирования через Postman.