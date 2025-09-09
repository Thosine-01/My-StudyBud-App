from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logoutUser, name='logout'),
    path('register/', views.registerUser, name='register'),
    path('room/<slug:pk>/', views.room, name='room'),
    path('create-room/', views.createRoom, name='create-room'),
    path('update-room/<slug:pk>/', views.UpdateRoom, name='update-room'),
    path('delete-room/<slug:pk>/', views.deleteRoom, name='delete-room'),
    path('delete-message/<slug:pk>/', views.deleteMessage, name='delete-message'),
    path('user-profile/<slug:pk>/', views.userProfile, name='user-profile')
]
