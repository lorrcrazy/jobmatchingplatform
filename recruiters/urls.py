from django.urls import path
from . import views
urlpatterns = [
    path('', views.index, name='recruiters.index'),
    path('jobs/', views.jobs, name='recruiters.jobs'),
    path('jobs/new/', views.job_create, name='recruiters.job_create'),
    path('jobs/moderation/', views.job_moderation, name='recruiters.job_moderation'),
    path('jobs/<int:job_id>/approve/', views.job_approve, name='recruiters.job_approve'),
    path('jobs/<int:job_id>/remove/', views.job_remove, name='recruiters.job_remove'),
    path('jobs/<int:job_id>/edit/', views.job_edit, name='recruiters.job_edit'),
    path('jobs/<int:job_id>/map/', views.map, name='recruiters.map'),
    path('jobs/<int:job_id>/manage/<int:type>', views.manage, name='recruiters.manage'),
    path('chat', views.chat, name='recruiters.chat'),
    path('message', views.message, name='recruiters.message'),
    path('email', views.email, name='recruiters.email'),
    path('send_email', views.send_email, name='recruiters.send_email'),
]
