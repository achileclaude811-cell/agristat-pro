from django.urls import path
from . import views

urlpatterns = [
    path('',                    views.dashboard,        name='dashboard'),
    path('fiches/',             views.liste_fiches,     name='liste_fiches'),
    path('fiches/ajouter/',     views.ajouter_fiche,    name='ajouter_fiche'),
    path('fiches/<int:pk>/',    views.detail_fiche,     name='detail_fiche'),
    path('fiches/<int:pk>/modifier/',   views.modifier_fiche,   name='modifier_fiche'),
    path('fiches/<int:pk>/supprimer/',  views.supprimer_fiche,  name='supprimer_fiche'),
    path('analyse/',            views.analyse,          name='analyse'),
    path('export/csv/',         views.exporter_csv,     name='exporter_csv'),
]
