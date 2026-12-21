from django.contrib.auth import get_user_model
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from users.models import Payment
from users.permissions import IsSelf
from users.serializers import (
    PaymentSerializer,
    UserFullSerializer,
    UserPublicSerializer,
)

User = get_user_model()


class PaymentViewSet(ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer

    filter_backends = (DjangoFilterBackend, OrderingFilter)

    filterset_fields = ("course", "lesson", "payment_method")

    ordering_fields = ("payment_date",)


class UserViewSet(ModelViewSet):
    queryset = User.objects.all()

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
