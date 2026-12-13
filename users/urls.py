from django.urls import path, include
from rest_framework.routers import SimpleRouter
from users.views import PaymentViewSet, UserProfileAPIView

router = SimpleRouter()
router.register(r'payments', PaymentViewSet)

urlpatterns = [
    path('<int:pk>/', UserProfileAPIView.as_view(), name='user-profile'),
    path('', include(router.urls)),
]
