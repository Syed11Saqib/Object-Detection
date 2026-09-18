# video_backend/app/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home'),  # Optional home route
    path('upload/', views.process_video, name='upload'), 
    path('result/', views.process_video, name='result'), # Add this line
    # other paths can go here
]
