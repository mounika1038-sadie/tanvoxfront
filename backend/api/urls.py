from django.urls import path

from api import views

urlpatterns = [
    # Main endpoints
    path('echo/', views.echo, name='echo'),
    path('csrf-token/', views.get_csrf, name='get-csrf'),
]
