from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Recruiter(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recruiter_user')

    def __str__(self):
            return f"Recruiter: {self.user.username}"

class Jobseeker(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='jobseeker_user')

    def __str__(self):
            return f"JobSeeker: {self.user.username}"