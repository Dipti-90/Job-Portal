from django.urls import path
from . import views

app_name = 'applications'

urlpatterns = [
    path('apply/<int:job_id>/', views.apply_job, name='apply_job'),
    path('my-applications/', views.my_applications, name='my_applications'),
    path('delete/<int:pk>/', views.delete_application, name='delete_application'),  # NEW
    path('<int:pk>/update-status/', views.update_status, name='update_status'),
]