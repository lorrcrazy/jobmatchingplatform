from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='jobseekers_index'),
    #path('jobs/', views.open_jobs, name='jobseekers_jobs'),
    path('jobs/<int:job_id>/apply/', views.apply_to_job, name='apply_to_job'),
    path('applications/<int:application_id>/status/', views.update_application_status, name='update_application_status'),
    path('applications/<int:application_id>/archive/', views.archive_application, name='archive_application'),
    path('applications/<int:application_id>/unarchive/', views.unarchive_application, name='unarchive_application'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/<str:username>/', views.view_profile, name='view_profile'),
    path('profiles', views.profiles, name='profiles'),
    path('jobs/', views.job_board, name='job_board'),
    path('map/', views.job_map, name='job_map'),
    path('jobs/<int:job_id>/', views.job_detail, name='job_detail'),
]
