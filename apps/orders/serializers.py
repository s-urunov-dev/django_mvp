from rest_framework import serializers
from .models import Order

class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['id', 'title', 'description', 'price', 'status', 'worker', 'created_at']
        read_only_fields = ['status', 'created_at', 'worker']



class OrderAssignSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
