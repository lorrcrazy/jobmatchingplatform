from django.db import models
from django.contrib.auth.models import User
# Create your models here.

class Message(models.Model):
    id = models.AutoField(primary_key=True)
    sender = models.ForeignKey(User, related_name='sent_messages', on_delete=models.CASCADE)
    recipient = models.ForeignKey(User, related_name='received_messages', on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
    message = models.CharField(max_length=1000, blank=True)

    def __str__(self):
            return f"Message: {self.id}"
    