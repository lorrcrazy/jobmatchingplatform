from django.urls import path
from . import views
urlpatterns = [
    path('choose_signup', views.choose_signup, name='accounts.choose_signup'),
    path('signup',views.signup, name='accounts.signup'),
    path('jobseeker_signup',views.jobseeker_signup, name='accounts.jobseeker_signup'),
    path('recruiter_signup', views.recruiter_signup, name='accounts.recruiter_signup'),
    path('login', views.login, name='accounts.login'),
]