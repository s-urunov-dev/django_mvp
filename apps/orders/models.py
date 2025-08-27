from django.db import models
from apps.core.models import User


class Order(models.Model):
    STATUS = (('created', 'Created'),
              ('paid', 'Paid'),
              ('canceled', 'Canceled'),
              ('accepted', 'Accepted'),
              ('completed', 'Completed'))
    client = models.ForeignKey(User, related_name='orders', on_delete=models.CASCADE)
    worker = models.ForeignKey(User, related_name='assigned_orders', on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS, default='created')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'#{self.id} - {self.title}'
