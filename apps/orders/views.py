from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from .models import Order
from .serializers import OrderSerializer, OrderAssignSerializer

@extend_schema(tags=['Orders'])
class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Order.objects.all()
        if user.role == 'client':
            return Order.objects.filter(client=user)
        if user.role == 'worker':
            return Order.objects.filter(status__in=['created', 'paid'])
        return Order.objects.none()

    def perform_create(self, serializer):
        serializer.save(client=self.request.user)

    @action(detail=False, methods=['post'], serializer_class=OrderAssignSerializer)
    def assign(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order_id = serializer.validated_data['order_id']

        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            return Response({"detail": "Order topilmadi."})

        user = request.user
        if getattr(user, "role", None) != "worker":
            return Response({"detail": "Faqat workerlar olishi mumkin."})

        if order.worker is not None:
            return Response({"detail": "Bu order allaqachon biriktirilgan."})

        order.worker = user
        order.status = "accepted"
        order.save()

        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f"client_{order.client.id}",
            {
                "type": "send_notification",
                "content": {
                    "message": f"Order #{order.id} workerga biriktirildi.",
                    "worker": {
                        "id": user.id,
                        "username": user.username,
                    },
                    "order_id": order.id,
                    "status": order.status
                }
            }
        )

        return Response(OrderSerializer(order).data)