from django.db.models.signals import post_save
from django.dispatch import receiver
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .models import Order


@receiver(post_save, sender=Order)
def order_created(sender, instance, created, **kwargs):
    if created:
        channel_layer = get_channel_layer()

        async_to_sync(channel_layer.group_send)(
            "workers",
            {"type": "send_notification", "content": {"message": f"Yangi buyurtma #{instance.id}: {instance.title}"}}
        )

        async_to_sync(channel_layer.group_send)(
            f"client_{instance.client.id}",
            {"type": "send_notification",
             "content": {"message": f"Sizning buyurtmangiz #{instance.id} uchun worker qidiryapti"}}
        )
