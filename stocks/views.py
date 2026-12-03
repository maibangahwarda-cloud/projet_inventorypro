from django.shortcuts import render
from .models import Produit

#STOCKS = [
 #   {"title": "Installer Django", "completed": True},
  #  {"title": "créer l'apllication stocks", "completed": True},
   # {"title": "Ecrire la vue", "completed": False},
#]
def home_stocks_view(request):
    context = {"stocks" : Produit.objects.none()}
    return render (request, 'stocks/home.html', context)

