from django.urls import path
from . import views

app_name = "stocks"

urlpatterns = [
    path('', views.home_stocks_view, name="home_stocks"),
]