from django.contrib.auth.models import AbstractUser
from django.db import models

class Entreprise(models.Model):
    class Statut(models.TextChoices):
        ACTIVE = "active", "ACTIVE"
        INACTIVE = "inactive", "Inactive"

    nom = models.CharField(max_length=150)
    adresse = models.CharField(max_length=255,blank=True)
    email = models.EmailField(blank=True)
    numero_registre = models.CharField(max_length=50, unique=True)
    date_creation = models.DateField(auto_now_add= True)
    statut = models.CharField(max_length=10, choices=Statut.choices,default=Statut.ACTIVE
    )

    def __str__(self):
        return super().nom

class Utilisateur(AbstractUser):
        """
        Remplace le modele utilisateur par defaut.
        - first_name / last_name = pénom / nom
        - password = mot_de_passe (stocké haché par django)
        dans settings.py : AUTH_USER_MODEL = "stock.Utilisateur"
        """
        class Role (models.TextChoices):
            ADMIN_GENERAL = "admin_general", "administrateur général"
            ADMIN_ENTREPRISE = "admin_entreprise", "Administrateur d'entreprise"
            GESTIONNAIRE = "gestionnaire", " Gestionnaire de stock"
            MAGASINIER = "magasinier", "Magasinier"

        class Statut(models.TextChoices):
            ACTIF = "actif", "Actif"
            INACTIF = "inactif", "Inactif"

        email = models.EmailField(unique=True)
        telephone = models.CharField(max_length=20, blank=True)
        role = models.CharField(max_length=20, choices=Role.choices)
        statut = models.CharField(max_length=10, choices=Statut.choices, default=Statut.ACTIF
        )
        #NULL uniquement pour l'administrateur général
        Entreprise = models.ForeignKey(Entreprise, on_delete=models.PROTECT, null=True, blank=True, related_name="utilisateur",
        )

        def __str__(self):
             return f"{self.first_name}{self.last_name}".strip() or self.username 

class Categorie(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    entreprise = models.ForeignKey(
          Entreprise, on_delete=models.CASCADE, related_name="categories"
     )

    class Meta:
          constraints = [
               models.UniqueConstraint(
                    fields=["entreprise", "nom"],
name="categorie_unique_par_entreprise"
               )
          ]
    def __str__(self):
             return self.nom

class Produit(models.Model):
     reference = models.CharField(max_length=50)
     nom = models.CharField(max_length=150)
     description = models.TextField(blank=True) 
     prix_achat = models.DecimalField(max_digits=12, decimal_places=2)
     prix_vente = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
     quantite_stock = models.PositiveIntegerField(default=0)
     seuil_alerte = models.PositiveIntegerField(default=0)
     seuil_max = models.PositiveIntegerField(null=True,blank=True)
     date_enregistrement = models.DateField(auto_now_add=True)
     entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE, related_name="produits")
     categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT, related_name="produits")

     class Meta: 
          constraints = [
               models.UniqueConstraint(fields=["entreprise", "reference"], name="produit_reference_unique_par_entreprise",)
          ]

     def __str__(self):
          return f"{self.reference} - {self.nom}"
class MouvementStock(models.Model):
    class Type(models.TextChoices):
               ENTREE = "entree", "Entrée"
               SORTIE = "sortie", "Sortie"
    type_mouvement = models.CharField(max_length=10, choices=Type.choices)
    quantite = models.PositiveIntegerField()
    date_mouvement = models.DateTimeField(auto_now_add=True)
    motif = models.CharField(max_length=255,blank=True)
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.PROTECT, related_name="mouvements")
    produit = models.ForeignKey(Produit, on_delete=models.PROTECT , related_name="mouvements" )

    def __str__(self):
               return f"{self.get_type_mouvement_display()} {self.quantite} x {self.produit}"

class AlerteStock(models.Model):
    class Niveau(models.TextChoices):
          FAIBLE = "faible", "Stock faible"
          RUPTURE = "rupture", "Rupture de stock"

    class Statut(models.TextChoices):
          ACTIVE = "active", "Active"
          TRAITE = "traitee", "Traitée"
    date_alerte = models.DateTimeField(auto_now_add=True)
    message = models.CharField(max_length=255)
    niveau = models.CharField(max_length=10,choices=Niveau.choices)
    statut = models.CharField(max_length=10, choices=Statut.choices, default=Statut.ACTIVE)
    Produit = models.ForeignKey(Produit, on_delete=models.CASCADE, related_name="alertes")

    def __str__(self):
          return f"{self.get_niveau_display()} - {self.Produit}"
     
class HistoriqueActivite(models.Model):
    action = models.CharField(max_length=100)
    date_action = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.PROTECT, related_name="activites")

    class Meta:
          ordering = ["-date_action"]

    def __str__(self):
          return f"{self.action} ({self.date_action:%d/%m/%Y %H:%M})"
     
    class Inventaire(models.Model):
          class Statut(models.TextChoices):
               EN_COURS = "en_cours" , "En cours"
               TERMINE = "termine" , "Terminé"
          date_inventaire = models.DateField()
          statut = models.CharField(max_length=10, choices=Statut.choices, default=Statut.EN_COURS)
          observation = models.TextField(blank=True)
          utilisateur = models.ForeignKey(Utilisateur, on_delete=models.PROTECT, related_name="inventaires")
          entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE, related_name="inventaires")

          def __str__(self):
               return f"Inventaire du {self.date_inventaire}"

    class LigneInventaire(models.Model):
       quantite_theorique = models.PositiveIntegerField()
       quantite_physique = models.PositiveIntegerField()
    inventaire = models.ForeignKey(Inventaire, on_delete=models.CASCADE, related_name="lignes")
    produit = models.ForeignKey(Produit, on_delete=models.PROTECT, related_name="lignes_inventaire")

    class Meta: 
          constraints = [models.UniqueConstraint(fields=["inventaire", "produit"], name="un_produit_par_inventaire",
        )
        ]

@property
def ecart(self):
     return self.quantite_physique - self.quantite_theorique

def __str__(self):
     return f"{self.produit} : écart {self.ecart}"
    


