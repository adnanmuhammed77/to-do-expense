from django.urls import path
from expenses import views

urlpatterns = [
    path('', views.dashboard, name='home'),
    path('edit/<int:pk>/', views.dashboard, name='edit'),
    path('delete/<int:pk>/', views.remove, name='remove'),
]
