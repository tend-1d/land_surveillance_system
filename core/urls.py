from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('aois/', views.aoi_list, name='aois'),
    path('analysis-jobs/', views.analysis_job_list, name='analysis_jobs'),
    path('analysis-jobs/run/', views.run_analysis, name='run_analysis'),
    path('alerts/', views.alert_list, name='alerts'),
    path('alerts/<int:pk>/', views.alert_detail, name='alert_detail'),
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
