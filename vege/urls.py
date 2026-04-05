from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_page, name='login'),
    path('register/', views.register, name='register'),
    path('receipes/', views.receipes, name='receipes'),
    path('explore/', views.explore_receipes, name='explore_receipes'),
    path('receipe/<id>/', views.receipe_detail, name='receipe_detail'),
    path('favorite/<id>/', views.toggle_favorite, name='toggle_favorite'),
    path('review/<id>/', views.submit_review, name='submit_review'),
    path('receipes/<id>/', views.update_receipe, name='update_receipe'),
    path('delete/<id>/', views.delete_receipe, name='delete_receipe'),
]
