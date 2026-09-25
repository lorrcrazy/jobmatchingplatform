from django.db import models
from django.contrib.auth.models import User #add to real jobpost model

from django.db import models
class Cartpost(models.Model):
    id = models.AutoField(primary_key=True)
    role = models.CharField(max_length=255)
    salary = models.IntegerField()
    company = models.CharField(max_length=255,null=True,blank=True)
    location = models.CharField(max_length=255,null=True,blank=True)
    image = models.ImageField(upload_to='company_images/',null=True,blank=True)
    def __str__(self):
        return str(self.id) + ' - ' + self.role
