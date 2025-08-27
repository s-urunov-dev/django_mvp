from django.shortcuts import get_object_or_404
from django.urls import reverse
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.orders.models import Order
from .models import Payment


@extend_schema(tags=['Payments'])
class PaymentCreateAPIView(APIView):
    def post(self, request, order_id):
        order = get_object_or_404(Order, id=order_id)
        payment, created = Payment.objects.get_or_create(order=order, defaults={"amount": order.price})
        payment_url = request.build_absolute_uri(reverse("payments:fake_gateway", args=[payment.id]))
        return Response({"payment_id": payment.id, "payment_url": payment_url})


@extend_schema(tags=['Payments'])
class FakeGatewayView(APIView):
    def get(self, request, payment_id):
        return Response({
            "message": "Fake payment gateway",
            "pay_url": request.build_absolute_uri(reverse("payments:callback", args=[payment_id])) + "?status=paid",
            "cancel_url": request.build_absolute_uri(
                reverse("payments:callback", args=[payment_id])) + "?status=canceled",
        })


@extend_schema(tags=['Payments'])
class PaymentCallbackView(APIView):
    def post(self, request, payment_id):
        status_param = request.query_params.get("status")
        payment = get_object_or_404(Payment, id=payment_id)

        if status_param == "paid":
            payment.status = "paid"
            payment.order.status = "paid"
        else:
            payment.status = "canceled"
            payment.order.status = "canceled"

        payment.save()
        payment.order.save()
        return Response({"message": f"Payment {payment.status}", "order_status": payment.order.status})
