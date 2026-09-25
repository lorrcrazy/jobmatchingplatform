from django.urls import path
from . import views
urlpatterns = [
    path('', views.index, name='cart.index'),
    path('<int:id>/add/', views.add, name='cart.add'),
    path('<int:id>/remove/', views.remove, name='cart.remove'),
    path('<int:id>/more/', views.more, name='cart.more'),
]
