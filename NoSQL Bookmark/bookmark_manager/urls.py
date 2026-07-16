from django.urls import path
from bookmark_manager import views

urlpatterns = [
    path('', views.bookmark_list, name='bookmark_list'),
    path('add/', views.bookmark_add, name='bookmark_add'),
    path('detail/<str:bid>/', views.bookmark_detail, name='bookmark_detail'),
    path('edit/<str:bid>/', views.bookmark_edit, name='bookmark_edit'),
    path('delete/<str:bid>/', views.bookmark_delete, name='bookmark_delete'),
]
