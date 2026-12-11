from django.contrib.auth import get_user_model
from rest_framework.serializers import ModelSerializer
from users.models import Payment

User = get_user_model()

class PaymentSerializer(ModelSerializer):
    class Meta:
        model = Payment
        fields = "__all__"


class UserProfileSerializer(ModelSerializer):
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = ("id", "email", "payments")