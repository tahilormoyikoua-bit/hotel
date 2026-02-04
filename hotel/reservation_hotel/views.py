from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.db.models import Q
from .models import Chambre, Reservation, TypeChambre
from datetime import date
from django.http import HttpResponse
def home(request):
    from .models import Chambre
 
    # Récupérer 3 chambres disponibles
    chambres_featured = Chambre.objects.filter(disponible=True)[:2]
    
    print("=" * 50)
    print(f"DEBUG: Nombre de chambres récupérées = {chambres_featured.count()}")
    for chambre in chambres_featured:
        print(f"  - Chambre {chambre.numero}")
    print("=" * 50)
    
    # Récupérer tous les types de chambres
    types_chambres = TypeChambre.objects.all()
    
    # Préparer les données à envoyer au template
    context = {
        'chambres_featured': chambres_featured,
        
    }
    
    # Renvoyer le template avec les données
    return render(request, 'home.html', context)


def chambres_list(request):
    """
    Affiche toutes les chambres disponibles
    """
    # Récupérer toutes les chambres disponibles
    chambres = Chambre.objects.filter(disponible=True)
    
    # Filtrer par capacité si demandé
    capacite = request.GET.get('capacite')
    if capacite:
        chambres = chambres.filter(capacite__gte=capacite)
    
    # Filtrer par prix maximum si demandé
    prix_max = request.GET.get('prix_max')
    if prix_max:
        chambres = chambres.filter(prix_nuit__lte=prix_max)
    
    # Filtrer par type de chambre si demandé
    type_chambre = request.GET.get('type')
    if type_chambre:
        chambres = chambres.filter(type_chambre__nom=type_chambre)
    
    context = {
        'chambres': chambres,
        'types_chambres': TypeChambre.objects.all(),
    }
    
    return render(request, 'chambres/list.html', context)



def chambre_detail(request, pk):
    """
    Affiche les détails d'une chambre spécifique
    pk = primary key (id de la chambre)
    """
    # Récupérer la chambre ou afficher erreur 404
    chambre = get_object_or_404(Chambre, pk=pk)
    
    # Transformer les équipements en liste
    equipements = chambre.equipements.split(',')
    equipements = [e.strip() for e in equipements]
    
    context = {
        'chambre': chambre,
        'equipements': equipements,
    }
    
    return render(request, 'chambres/detail.html', context)



def user_register(request):
    """
    Permet à un utilisateur de créer un compte
    """
    # Si déjà connecté, rediriger vers accueil
    if request.user.is_authenticated:
        return redirect('home')
    
    # Si formulaire soumis (POST)
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Compte créé avec succès ! Bienvenue.')
            return redirect('home')
    else:
        # Afficher le formulaire vide (GET)
        form = UserCreationForm()
    
    return render(request, 'accounts/register.html', {'form': form})



def user_login(request):
    """
    Permet à un utilisateur de se connecter
    """
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Bienvenue {username} !')
                return redirect('home')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    else:
        form = AuthenticationForm()
    
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def user_logout(request):
    """
    Déconnecte l'utilisateur
    """
    logout(request)
    messages.info(request, 'Vous êtes déconnecté.')
    return redirect('home')



@login_required
def create_reservation(request, chambre_id):
    """
    Permet de créer une réservation
    Nécessite d'être connecté (@login_required)
    """
    chambre = get_object_or_404(Chambre, pk=chambre_id)
    
    if request.method == 'POST':
        # Récupérer les données du formulaire
        date_arrivee = request.POST.get('date_arrivee')
        date_depart = request.POST.get('date_depart')
        nb_personnes = request.POST.get('nb_personnes')
        commentaire = request.POST.get('commentaire', '')
        
        # Convertir les dates
        from datetime import datetime
        date_arrivee = datetime.strptime(date_arrivee, '%Y-%m-%d').date()
        date_depart = datetime.strptime(date_depart, '%Y-%m-%d').date()
        
        # Calculer le prix total
        nb_jours = (date_depart - date_arrivee).days
        prix_total = chambre.prix_nuit * nb_jours
        
        # Créer la réservation
        reservation = Reservation.objects.create(
            client=request.user,
            chambre=chambre,
            date_arrivee=date_arrivee,
            date_depart=date_depart,
            nb_personnes=nb_personnes,
            prix_total=prix_total,
            commentaire=commentaire,
            statut='EN_ATTENTE'
        )
        
        messages.success(request, f'Réservation créée ! Total: {prix_total}€')
        return redirect('mes_reservations')
    
    context = {
        'chambre': chambre,
        'date_min': date.today(),
    }
    
    return render(request, 'reservations/create.html', context)


@login_required
def mes_reservations(request):
    """
    Affiche toutes les réservations de l'utilisateur connecté
    """
    reservations = Reservation.objects.filter(client=request.user).order_by('-date_creation')
    
    context = {
        'reservations': reservations,
    }
    
    return render(request, 'reservations/mes_reservations.html', context)



@login_required
def annuler_reservation(request, pk):
    """
    Permet d'annuler une réservation
    """
    reservation = get_object_or_404(Reservation, pk=pk, client=request.user)
    
    # Vérifier que la réservation peut être annulée
    if reservation.statut in ['EN_ATTENTE', 'CONFIRMEE']:
        reservation.statut = 'ANNULEE'
        reservation.save()
        messages.success(request, 'Réservation annulée avec succès.')
    else:
        messages.error(request, 'Cette réservation ne peut pas être annulée.')
    
    return redirect('mes_reservations')
