from django.contrib import admin

# Register your models here.
from .models import Cartpost #, Report
admin.site.register(Cartpost)
#admin.site.register(Report)