from django.urls import path
from . import views
urlpatterns = [
    path('', views.index, name='home.index'),
    path('chat/<str:text>', views.chat, name='home.chat'),
    path('send/<str:recipient>', views.send, name='home.send'),
]