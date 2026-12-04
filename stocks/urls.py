#from django.urls import path
#from . import views

#app_name = "stocks"

#urlpatterns = [
#    path('', views.home_stocks_view, name="home_stocks"),
#]

from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path(
        "connexion/",
        auth_views.LoginView.as_view(
            template_name="stocks/connexion.html", next_page="dashboard"
        ),
        name="connexion",
    ),
    path(
        "deconnexion/",
        auth_views.LogoutView.as_view(next_page="connexion"),
        name="deconnexion",
    ),
]
