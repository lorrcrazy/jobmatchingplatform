from django.contrib import admin
from .models import Recruiter, Jobseeker

# Register your models here.
admin.site.register(Recruiter)
admin.site.register(Jobseeker)