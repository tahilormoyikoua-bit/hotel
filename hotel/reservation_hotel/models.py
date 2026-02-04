from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal


class TypeChambre(models.Model):
    """Définit les différents types de chambres"""
    
    TYPES = [
        ('SIMPLE', 'Chambre Simple'),
        ('DOUBLE', 'Chambre Double'),
        ('SUITE', 'Suite'),
        ('DELUXE', 'Chambre Deluxe'),
        ('FAMILIALE', 'Chambre Familiale'),
    ]
    
    nom = models.CharField(max_length=50, choices=TYPES, unique=True)
    description = models.TextField()
    
    class Meta:
        verbose_name = "Type de chambre"
        verbose_name_plural = "Types de chambres"
    
    def __str__(self):
        return self.get_nom_display()


class Chambre(models.Model):
    """Représente une chambre d'hôtel"""
    
    numero = models.CharField(max_length=10, unique=True, verbose_name="Numéro")
    type_chambre = models.ForeignKey(TypeChambre, on_delete=models.PROTECT)
    prix_nuit = models.DecimalField(max_digits=8, decimal_places=2)
    capacite = models.IntegerField(validators=[MinValueValidator(1)])
    superficie = models.DecimalField(max_digits=5, decimal_places=2)
    description = models.TextField()
    equipements = models.TextField(help_text="Séparez par des virgules")
    image = models.ImageField(upload_to='chambres/', blank=True, null=True)
    disponible = models.BooleanField(default=True)
    date_ajout = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Chambre"
        verbose_name_plural = "Chambres"
        ordering = ['numero']
    
    def __str__(self):
        return f"Chambre {self.numero}"


class Reservation(models.Model):
    """Représente une réservation"""
    
    STATUTS = [
        ('EN_ATTENTE', 'En attente'),
        ('CONFIRMEE', 'Confirmée'),
        ('ANNULEE', 'Annulée'),
        ('TERMINEE', 'Terminée'),
    ]
    
    client = models.ForeignKey(User, on_delete=models.CASCADE)
    chambre = models.ForeignKey(Chambre, on_delete=models.PROTECT)
    date_arrivee = models.DateField()
    date_depart = models.DateField()
    nb_personnes = models.IntegerField(validators=[MinValueValidator(1)])
    prix_total = models.DecimalField(max_digits=10, decimal_places=2)
    statut = models.CharField(max_length=20, choices=STATUTS, default='EN_ATTENTE')
    commentaire = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Réservation"
        verbose_name_plural = "Réservations"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"Réservation #{self.id} - {self.client.username}"
    
    def calculer_duree(self):
        """Calcule la durée en jours"""
        return (self.date_depart - self.date_arrivee).days