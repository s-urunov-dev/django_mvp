from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_CHOICES = (('client', 'Client'), ('worker', 'Worker'), ('admin', 'Admin'))
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='client')
    specialization = models.CharField(max_length=100, blank=True, null=True)
