# LMS Project

Django-проект с REST API для управления курсами и уроками.

## API Документация: Пользователи и Платежи

В проекте реализован модуль управления пользователями и их платежами, включающий создание транзакций, фильтрацию, сортировку и вывод истории оплат.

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
- payment — модель платежей пользователя курсов или отдельных уроков
- lms — модели курсов и уроков + API

## Модели

User (приложение users) — наследуется от AbstractUser, авторизация по email, дополнительные поля: phone, city, avatar.

Payment (приложение users) - user, payment_date, course, lesson, amount, payment_method

Course (приложение lms): title, preview, description.

Lesson (приложение lms): title, description, preview, video_url, course (FK на Course).

### Примечание

На данном этапе проект без авторизации — все эндпоинты открыты для тестирования через Postman.
Ниже представлен список всех доступных эндпоинтов API
- Приложение: LMS (Обучение)
`http://127.0.0.1:8000/lms/`
- Курсы (Courses)
  * `GET /lms/` — получить список всех курсов.
  * `POST /lms/` — создать новый курс.
  * `GET /lms/{id}/` — получить информацию о конкретном курсе (включая список уроков и их количество).
  * `PUT /lms/{id}/` — полное обновление курса.
  * `PATCH /lms/{id}/` — частичное обновление курса.
  * `DELETE /lms/{id}/` — удалить курс.
- Уроки (Lessons)
  * `GET /lms/lessons/` — получить список всех уроков.
  * `POST /lms/lessons/create/` — создать новый урок.
  * `GET /lms/lessons/{id}/` — получить информацию о конкретном уроке.
  * `PUT /lms/lessons/{id}/update/` — полное обновление урока.
  * `PATCH /lms/lessons/{id}/update/` — частичное обновление урока.
  * `DELETE /lms/lessons/{id}/delete/` — удалить урок.
- Приложение: USERS (Пользователи и Платежи)
Базовый URL: `http://127.0.0.1:8000/users/`
- Профиль пользователя
`/users/{id}/`
- Платежи (Payments)
  * `GET /users/payments/` — получить список всех платежей.
  * `POST /users/payments/` — создать новый платеж.
  * `GET /users/payments/{id}/` — получить информацию о конкретном платеже.
  * `PUT /users/payments/{id}/` — полное обновление данных платежа.
  * `PATCH /users/payments/{id}/` — частичное обновление (например, изменение суммы).
  * `DELETE /users/payments/{id}/` — удалить запись о платеже.
- Для эндпоинта `GET /users/payments/` доступны параметры:
  * `?ordering=payment_date` (сначала старые) или `?ordering=-payment_date` (сначала новые) — сортировка по дате.
  * `?course={id}` — фильтрация по ID курса.
  * `?lesson={id}` — фильтрация по ID урока.
  * `?payment_method=cash` или `?payment_method=transfer` — фильтрация по способу оплаты.

### Тестовые данные (Фикстуры / Кастомные команды)
Для быстрого наполнения базы данных тестовыми пользователями, курсами, уроками и платежами реализована кастомная management-команда.
Как запустить:
```
python manage.py create_payments
```
