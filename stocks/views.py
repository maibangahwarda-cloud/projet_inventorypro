from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import DecimalField, F, Sum
from django.core.exceptions import PermissionDenied
from .models import Utilisateur, Produit, Categorie, MouvementStock, AlerteStock

#@login_required
#def home_stocks_view(request):
 #   e = request.user.entreprise
  #  if e is None:
   #      raise PermissionDenied("compte sans entreprise")
    #context ={
     #   "total_produits" : Produit.objects.filter(entreprise=e).count(),
      #  "total_categories": Categorie.objects.filter(entreprise=e).count(),
       # "total_mouvements": MouvementStock.objects.filter(produit_entreprise=e).count(),
        #"total_alertes": AlerteStock.objects.filter(produit_entreprise=e, statut="active").count(),
        #}
    #return render (request, 'stocks/home.html', context)

@login_required(login_url="connexion")
def dashboard(request):
    user = request.user
    voit_tout = user.is_superuser or user.role == Utilisateur.Role.ADMIN_GENERAL

    produits = Produit.objects.all()
    categories = Categorie.objects.all()
    mouvements = MouvementStock.objects.all()

    # Chaque utilisateur ne voit que les données de son entreprise
    if not voit_tout:
        if user.entreprise_id is None:
            produits = produits.none()
            categories = categories.none()
            mouvements = mouvements.none()
        else:
            produits = produits.filter(entreprise_id=user.entreprise_id)
            categories = categories.filter(entreprise_id=user.entreprise_id)
            mouvements = mouvements.filter(produit__entreprise_id=user.entreprise_id)

    valeur = produits.aggregate(
        total=Sum(
            F("quantite_stock") * F("prix_achat"),
            output_field=DecimalField(max_digits=18, decimal_places=2),
        )
    )["total"] or 0

    stock_faible = produits.filter(quantite_stock__lte=F("seuil_alerte"))
    nb_produits = produits.count()
    nb_faible = stock_faible.count()
    sante = round((nb_produits - nb_faible) * 100 / nb_produits) if nb_produits else 0

    par_categorie = (
        produits.values("categorie_id", "categorie__nom")
        .annotate(total=Sum("quantite_stock"))
        .order_by("categorie__nom")
    )

    contexte = {
        "nb_produits": nb_produits,
        "nb_categories": categories.count(),
        "valeur_stock": valeur,
        "nb_faible": nb_faible,
        "sante": sante,
        "stock_faible": stock_faible.order_by("quantite_stock")[:5],
        "mouvements": mouvements.select_related("produit", "utilisateur")
        .order_by("-date_mouvement")[:5],
        "graphique": {
            "noms": [c["categorie__nom"] for c in par_categorie],
            "totaux": [c["total"] for c in par_categorie],
        },
        "gere_utilisateurs": user.is_superuser
        or user.role
        in (Utilisateur.Role.ADMIN_GENERAL, Utilisateur.Role.ADMIN_ENTREPRISE),
    }
    return render(request, "stocks/dashboard.html", contexte)
