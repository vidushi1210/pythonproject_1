
from django.urls import path
from . import views

app_name = 'videos'

urlpatterns = [
    path('', views.home, name='home'),
    path('upload/', views.upload_video, name='upload'),

    # Video detail page (shows full info + player)
    path('video/<int:pk>/', views.video_detail, name='detail'),

    # Delete endpoint (POST only) - shows no GET page, handled via modal/form
    path('video/<int:pk>/delete/', views.delete_video, name='delete'),
]
