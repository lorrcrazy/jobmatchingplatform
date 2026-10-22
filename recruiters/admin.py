from django.contrib import admin
from .models import Job, Message, Report, SavedSearch
# Register your models here.
admin.site.register(Message)
admin.site.register(Report)
admin.site.register(SavedSearch)

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'recruiter',
        'location',
        'work_mode',
        'status',
        'updated_at',
    )
    list_filter = ('status', 'work_mode', 'visa_sponsorship')
    search_fields = ('title', 'description', 'location', 'recruiter__user__username')
