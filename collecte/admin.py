from django.contrib import admin
from .models import FicheElevage


@admin.register(FicheElevage)
class FicheElevageAdmin(admin.ModelAdmin):
    list_display  = ['nom_eleveur', 'espece', 'localite', 'effectif_total', 'etat_sante', 'date_collecte']
    list_filter   = ['espece', 'etat_sante', 'systeme_elevage', 'vaccination']
    search_fields = ['nom_eleveur', 'localite', 'region']
    date_hierarchy = 'date_collecte'
    ordering      = ['-date_collecte']
