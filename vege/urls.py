from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_page, name='login'),
    path('register/', views.register, name='register'),
    path('receipes/', views.receipes, name='receipes'),
    path('receipes/<id>/', views.update_receipe, name='update_receipe'),
    path('delete/<id>/', views.delete_receipe, name='delete_receipe'),
]
