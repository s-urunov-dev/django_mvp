from django.urls import path
from .views import PaymentCreateAPIView, FakeGatewayView, PaymentCallbackView

app_name = "payments"

urlpatterns = [
    path("create/<int:order_id>/", PaymentCreateAPIView.as_view(), name="create"),
    path("fake-gateway/<int:payment_id>/", FakeGatewayView.as_view(), name="fake_gateway"),
    path("callback/<int:payment_id>/", PaymentCallbackView.as_view(), name="callback"),
]
