from django.urls import path

from . import views

urlpatterns = [
    path('', views.JobListView.as_view(), name='job_list'),
    path('jobs/<int:pk>/', views.JobDetailView.as_view(), name='job_detail'),
    path('jobs/<int:pk>/apply/', views.ApplicationCreateView.as_view(), name='job_apply'),
    path('dashboard/', views.RecruiterDashboardView.as_view(), name='recruiter_dashboard'),
    path('applications/<int:pk>/status/', views.update_application_status, name='update_status'),
]
