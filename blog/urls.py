
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('create/', views.create_article, name='create_article'),
    path('edit/<int:article_id>/', views.edit_article, name='edit_article'),
    path('delete/<int:article_id>/', views.delete_article, name='delete_article'),
    path('profile/', views.profile, name='profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('like/<int:article_id>/', views.like_article, name='like_article'),
    path('follow/<int:user_id>/', views.follow_user, name='follow_user'),
    path('user/<int:user_id>/', views.user_profile, name='user_profile'),
    path('user/<int:user_id>/followers/', views.followers_list, name='followers_list'),
    path('user/<int:user_id>/following/', views.following_list, name='following_list'),
    path('notifications/', views.notifications, name='notifications'),
    path('messages/', views.messages_list, name='messages_list'),
    path('messages/<int:user_id>/', views.dialog, name='dialog'),
    path('search/', views.search_users, name='search_users'),
]
