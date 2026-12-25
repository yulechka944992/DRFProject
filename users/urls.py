from django.urls import path, include
from rest_framework.routers import SimpleRouter

from users.apps import UsersConfig
from users.views import PaymentViewSet, UserViewSet, CustomTokenObtainPairView, CustomTokenRefreshView, \
    BuyCourseAPIView, CheckPaymentStatusAPIView

app_name = UsersConfig.name

router = SimpleRouter()
router.register(r"payments", PaymentViewSet, basename="payments")
router.register(r"", UserViewSet, basename="users")

urlpatterns = [
    path("token/", CustomTokenObtainPairView.as_view(), name="token"),
    path("token/refresh/", CustomTokenRefreshView.as_view(), name="token_refresh"),
    path("payments/buy/", BuyCourseAPIView.as_view(), name="buy-course"),
    path(
        "payments/status/",
        CheckPaymentStatusAPIView.as_view(),
        name="payment-status",
    ),
    path("", include(router.urls)),
]
