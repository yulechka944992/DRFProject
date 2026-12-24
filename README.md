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

Payment (приложение users) - user, payment_date, course, lesson, amount, payment_method, payment_url, stripe_session_id, status 

Course (приложение lms): title, preview, description.

Lesson (приложение lms): title, description, preview, video_url, course (FK на Course).

## 🔐 Аутентификация и авторизация

В проекте настроена JWT-аутентификация с помощью библиотеки `djangorestframework-simplejwt`. Все эндпоинты по умолчанию закрыты авторизацией (`IsAuthenticated`), кроме эндпоинтов регистрации и получения токенов.

## Оплата курсов через Stripe

Реализована интеграция с платёжной системой Stripe (тестовый режим) для оплаты курсов. Основной сценарий: запрос на покупку → создание продукта, цены и Checkout-сессии → получение ссылки на оплату.

### Настройка

В `.env` необходимо указать тестовый секретный ключ Stripe:

STRIPE_SECRET_KEY=sk_test_...

В settings.py:
```
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY")
```

Библиотека: stripe (установка: pip install stripe).

##  Документация API (Swagger / ReDoc)

Для генерации документации используется библиотека **drf-yasg**.

### Доступные адреса

* **Swagger UI:** `/swagger/`
* **ReDoc:** `/redoc/`
* **OpenAPI-схема (JSON):** `/swagger.json`

### Подключение

В `INSTALLED_APPS` добавлено приложение `drf_yasg`.

#### Ручное описание эндпоинтов
drf-yasg автоматически описывает стандартные ModelViewSet и GenericAPIView, но для нестандартных эндпоинтов использован декоратор @swagger_auto_schema:

    SubscriptionAPIView (POST /lms/subscribe/)

    BuyCourseAPIView (POST /users/payments/buy/)

    CheckPaymentStatusAPIView (GET /users/payments/status/)

    TokenObtainPairView и TokenRefreshView (кастомные обёртки)

    UserViewSet.retrieve и destroy

    CourseViewSet.destroy и LessonDestroyAPIView.delete

    Фильтры платежей (PaymentViewSet.list)

### Эндпоинты аутентификации
**Получение пары токенов (access / refresh)**
  * `POST /users/token/`
Ответ содержит access и refresh токены.
**Обновление access-токена**
  * `POST /users/token/refresh/`
**Регистрация пользователя**
  * `POST /users/`

#### Использование токена

Для доступа к защищённым эндпоинтам передавайте заголовок:

Authorization: Bearer <access_token>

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
Для создания суперпользователя:
```
python manage.py create_superuser
```
Для быстрого наполнения базы данных тестовыми пользователями, курсами, уроками и платежами реализована кастомная management-команда:
```
python manage.py create_payments
```
Создана группа Moders. Для автоматического создания группы используется кастомная management-команда:
```
python manage.py create_groups
```

Пользователи добавляются в группу через админ-панель Django.

**Права модератора:**

✅ Просмотр любых курсов и уроков.
✅ Редактирование любых курсов и уроков.
❌ Создание курсов и уроков (запрещено).
❌ Удаление курсов и уроков (запрещено).

**Права обычных пользователей (не модераторов):**

✅ Создание курсов и уроков.
✅ Просмотр, редактирование и удаление только своих курсов и уроков.
❌ Доступ к чужим объектам запрещён.

**Права владельца (обычного пользователя):**

✅ Создание курсов и уроков (объект автоматически привязывается к владельцу через `perform_create`).
✅ Просмотр, редактирование и удаление **только своих** курсов и уроков.
✅ Просмотр списка курсов/уроков — только собственные объекты (фильтрация в `get_queryset`).
❌ Создание и редактирование чужих объектов (запрещено).
❌ Удаление чужих объектов (запрещено).

## ✅ Валидация ссылок

Для материалов курсов и уроков реализована проверка ссылок: разрешены только ссылки на YouTube.

* Файл валидатора: `lms/validators.py`

Разрешены домены: youtube.com, www.youtube.com, m.youtube.com, youtu.be.

## Пагинация
Для списков курсов и уроков реализована постраничная пагинация.

    Файл пагинатора: lms/paginators.py

    Класс: CustomPagination (наследуется от PageNumberPagination)

Примеры запросов:

    GET /lms/?page=2 — вторая страница курсов.

    GET /lms/lessons/?page_size=10 — 10 уроков на странице.

    GET /lms/lessons/?page_size=100 — вернётся не более 50 записей (max_page_size)

## Тестирование и покрытие кода
В проекте реализованы автоматические тесты для всех ключевых эндпоинтов:

    CRUD уроков (lms)

    CRUD курсов (lms)

    Подписка на обновления курса (lms)

    Пользователи и профили (users)

    Платежи и фильтрация (users)

    JWT-аутентификация (users)

Тесты написаны с использованием django.test.TestCase и APIClient. Аутентификация пользователей в тестах выполняется через self.client.force_authenticate().

**Запуск тестов**
```
python manage.py test
```

**Проверка покрытия тестами**

Для расчёта покрытия используется библиотека coverage.

**Запуск тестов с замером покрытия:**
```
coverage run --source='lms,users' manage.py test
```

**Откройте файл htmlcov/index.html в браузере, чтобы увидеть детальную статистику покрытия по каждому модулю.**