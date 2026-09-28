from django.urls import path
from . import views
urlpatterns = [
    path('signup', views.signup, name='accounts.signup'),
    path('login', views.login, name='accounts.login'),
    path('logout', views.logout, name='accounts.logout'),
    path('choose_signup', views.choose_signup, name='accounts.choose_signup'),
    path('jobseeker_signup',views.jobseeker_signup, name='accounts.jobseeker_signup'),
    path('recruiter_signup', views.recruiter_signup, name='accounts.recruiter_signup'),
]
