from django.urls import path
from . import views
urlpatterns = [
    path('', views.index, name='recruiters.index'),
    path('chat', views.chat, name='recruiters.chat'),
    path('message', views.message, name='recruiters.message'),
    path('email', views.email, name='recruiters.email'),
    path('send_email', views.send_email, name='recruiters.send_email'),
]