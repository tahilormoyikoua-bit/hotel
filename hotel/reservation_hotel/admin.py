from django.contrib import admin
from .models import TypeChambre, Chambre, Reservation


# Register your models here.
@admin.register(TypeChambre)
class TypeChambreAdmin(admin.ModelAdmin):
    list_display = ['nom', 'description']
    search_fields = ['nom']
    
@admin.register(Chambre)
class ChambreAdmin(admin.ModelAdmin):
    list_display = ['numero', 'type_chambre', 'prix_nuit', 'capacite', 'disponible']
    list_filter = ['type_chambre', 'disponible', 'capacite']
    search_fields = ['numero', 'description']
    list_editable = ['disponible']  # Modifier directement dans la liste


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['id', 'client', 'chambre', 'date_arrivee', 'date_depart', 
                    'statut', 'prix_total']
    list_filter = ['statut', 'date_arrivee']
    search_fields = ['client__username', 'chambre__numero']
    date_hierarchy = 'date_creation'