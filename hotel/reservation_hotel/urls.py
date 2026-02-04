from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('chambres/', views.chambres_list, name='chambres_list'),
    path('chambres/<int:pk>/', views.chambre_detail, name='chambre_detail'),
    
   
    path('inscription/', views.user_register, name='register'),
    path('connexion/', views.user_login, name='login'),
    path('deconnexion/', views.user_logout, name='logout'),
    
 
    path('reserver/<int:chambre_id>/', views.create_reservation, name='create_reservation'),
    path('mes-reservations/', views.mes_reservations, name='mes_reservations'),
    path('annuler-reservation/<int:pk>/', views.annuler_reservation, name='annuler_reservation'),
]