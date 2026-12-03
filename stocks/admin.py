from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (Entreprise, Utilisateur, Categorie, Produit, MouvementStock, AlerteStock, HistoriqueActivite, Inventaire, LigneInventaire )

admin.site.register(Utilisateur, UserAdmin)
admin.site.register(Entreprise)
admin.site.register(Categorie)
admin.site.register(Produit)