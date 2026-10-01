from django.urls import path
from . import views

app_name = 'maintenance'

urlpatterns = [
    path('visit-request/', views.visit_request, name='visit_request'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
