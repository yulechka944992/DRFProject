from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from rest_framework import status
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from django.shortcuts import get_object_or_404
from lms.models import Course
from users import services
from users.models import Payment
from users.permissions import IsSelf
from users.serializers import (
    PaymentSerializer,
    UserFullSerializer,
    UserPublicSerializer,
)
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
import stripe

User = get_user_model()


class PaymentViewSet(ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer

    filter_backends = (DjangoFilterBackend, OrderingFilter)

    filterset_fields = ("course", "lesson", "payment_method")

    ordering_fields = ("payment_date",)

    @swagger_auto_schema(
        operation_description='Удалить платеж по ID',
        responses={204: 'Платеж удален', 403: 'Нет прав', 404: 'Не найден'},
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class UserViewSet(ModelViewSet):
    queryset = User.objects.all()

    @swagger_auto_schema(
        operation_description='Получить список всех пользователей',
        responses={200: 'Список пользователей'},
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description='Получить профиль пользователя по ID. Свой профиль возвращается полностью, чужой — только публичные данные.',
        responses={
            200: openapi.Response(
                description='Профиль пользователя',
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'id': openapi.Schema(type=openapi.TYPE_INTEGER),
                        'email': openapi.Schema(type=openapi.TYPE_STRING),
                        'first_name': openapi.Schema(type=openapi.TYPE_STRING),
                        'last_name': openapi.Schema(type=openapi.TYPE_STRING),
                        'phone': openapi.Schema(type=openapi.TYPE_STRING),
                        'country': openapi.Schema(type=openapi.TYPE_STRING),
                        'avatar': openapi.Schema(type=openapi.TYPE_STRING),
                        'payments': openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(type=openapi.TYPE_OBJECT),
                        ),
                    },
                ),
            ),
            401: 'Неавторизован',
            404: 'Пользователь не найден',
        },
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description='Удалить пользователя по ID. Доступно только владельцу профиля.',
        responses={
            204: openapi.Response(description='Пользователь удалён'),
            403: 'Нет прав на удаление чужого профиля',
            404: 'Пользователь не найден',
        },
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    def get_serializer_class(self):
        if self.action == "retrieve":
            if self.request.user == self.get_object():
                return UserFullSerializer
            return UserPublicSerializer
        if self.action == "list":
            return UserPublicSerializer
        return UserFullSerializer

    def get_permissions(self):
        if self.action == "create":
            return [AllowAny()]
        if self.action in ("update", "partial_update", "destroy"):
            return [IsAuthenticated(), IsSelf()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        user = User(email=serializer.validated_data["email"])
        user.set_password(serializer.validated_data["password"])
        user.save()
        serializer.instance = user
        return user


class CustomTokenObtainPairView(TokenObtainPairView):
    @swagger_auto_schema(
        operation_description='Получение пары access/refresh токенов по email и паролю',
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['email', 'password'],
            properties={
                'email': openapi.Schema(type=openapi.TYPE_STRING, format=openapi.FORMAT_EMAIL),
                'password': openapi.Schema(type=openapi.TYPE_STRING),
            },
        ),
        responses={
            200: openapi.Response(
                description='Токены успешно получены',
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'refresh': openapi.Schema(type=openapi.TYPE_STRING),
                        'access': openapi.Schema(type=openapi.TYPE_STRING),
                    },
                ),
            ),
            401: 'Неверные учётные данные',
        },
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class CustomTokenRefreshView(TokenRefreshView):
    @swagger_auto_schema(
        operation_description='Обновление access-токена по refresh-токену',
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['refresh'],
            properties={
                'refresh': openapi.Schema(type=openapi.TYPE_STRING),
            },
        ),
        responses={
            200: openapi.Response(
                description='Новый access-токен',
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={'access': openapi.Schema(type=openapi.TYPE_STRING)},
                ),
            ),
            401: 'Неверный или просроченный токен',
        },
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class BuyCourseAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_description="Создать платёж и получить ссылку на оплату курса через Stripe",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["course_id"],
            properties={
                "course_id": openapi.Schema(type=openapi.TYPE_INTEGER, description="ID курса"),
            },
        ),
        responses={
            200: openapi.Response(
                description="Ссылка на оплату",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "payment_url": openapi.Schema(type=openapi.TYPE_STRING),
                        "payment_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                        "session_id": openapi.Schema(type=openapi.TYPE_STRING),
                    },
                ),
            ),
            404: "Курс не найден",
        },
    )
    def post(self, request):
        course_id = request.data.get("course_id")
        course = get_object_or_404(Course, id=course_id)

        if not course.price:
            return Response(
                {"detail": "У курса не указана цена"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        #цена в копейках
        amount_cents = int(course.price * 100)

        try:
            #продукт
            product = services.create_product(
                name=course.title,
                description=course.description or "",
            )

            #цена
            price = services.create_price(
                product_id=product["id"],
                amount=amount_cents,
            )

            #сессия
            session = services.create_checkout_session(price_id=price["id"])

        except stripe.error.StripeError as e:
            return Response(
                {"detail": f"Ошибка Stripe: {str(e)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        #сохраняем Payment
        payment = Payment.objects.create(
            user=request.user,
            course=course,
            amount=course.price,
            payment_method="transfer",
            payment_url=session["url"],
            payment_date=timezone.now().date(),
            stripe_session_id=session["id"],
        )

        return Response(
            {
                "payment_url": payment.payment_url,
                "payment_id": payment.id,
                "session_id": session["id"],
            },
            status=status.HTTP_200_OK,
        )

class CheckPaymentStatusAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_description="Проверить статус оплаты по ID сессии Stripe",
        manual_parameters=[
            openapi.Parameter(
                "session_id",
                openapi.IN_QUERY,
                type=openapi.TYPE_STRING,
                required=True,
                description="ID сессии Stripe (cs_test_...)",
            ),
        ],
        responses={
            200: openapi.Response(
                description="Статус оплаты",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "session_id": openapi.Schema(type=openapi.TYPE_STRING),
                        "payment_status": openapi.Schema(type=openapi.TYPE_STRING),
                        "status": openapi.Schema(type=openapi.TYPE_STRING),
                    },
                ),
            ),
            404: "Платёж не найден",
        },
    )
    def get(self, request):
        session_id = request.query_params.get("session_id")
        payment = get_object_or_404(
            Payment, stripe_session_id=session_id, user=request.user
        )

        try:
            session = services.retrieve_checkout_session(session_id)
        except stripe.error.StripeError as e:
            return Response(
                {"detail": f"Ошибка Stripe: {str(e)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        payment.status = session["payment_status"]
        payment.save()


        return Response(
            {
                "session_id": session_id,
                "payment_status": session["payment_status"],
                "status": session["status"],
            },
            status=status.HTTP_200_OK,
        )