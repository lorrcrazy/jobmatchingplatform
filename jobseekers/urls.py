from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='jobseekers_index'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/map-filter/', views.mapfilter_wdummy, name='mapfilter_wdummy'),
    path('profile/<str:username>/', views.view_profile, name='view_profile'),
]
