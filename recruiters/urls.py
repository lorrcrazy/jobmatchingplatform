from django.urls import path
from . import views
urlpatterns = [
    path('', views.index, name='recruiters.index'),
    path('/chat', views.chat, name='recruiters.chat'),
    path('/message', views.message, name='recruiters.message'),
]