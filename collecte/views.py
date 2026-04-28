from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.db.models import Avg, Sum, Count, Min, Max
from django.contrib import messages
import json
import csv
import statistics

from .models import FicheElevage
from .forms import FicheElevageForm


def dashboard(request):
    fiches = FicheElevage.objects.all()
    total = fiches.count()

    if total == 0:
        context = {
            'total': 0,
            'stats': {},
            'chart_especes': '{}',
            'chart_sante': '{}',
            'chart_mortalite': '{}',
            'recent': [],
        }
        return render(request, 'collecte/dashboard.html', context)

    # ─── Statistiques globales ───────────────────────────────────────
    agg = fiches.aggregate(
        effectif_total=Sum('effectif_total'),
        poids_moy=Avg('poids_moyen'),
        mortalite_moy=Avg('taux_mortalite'),
        prod_moy=Avg('production_journaliere'),
        cout_total=Sum('cout_alimentation_mensuel'),
        revenu_total=Sum('revenu_mensuel_estime'),
    )

    # ─── Répartition par espèce ──────────────────────────────────────
    par_espece = (
        fiches.values('espece')
              .annotate(nb=Count('id'), effectif=Sum('effectif_total'))
              .order_by('-nb')
    )
    espece_labels = [FicheElevage(espece=e['espece']).get_espece_display() for e in par_espece]
    espece_counts  = [e['nb'] for e in par_espece]
    espece_effectifs = [e['effectif'] for e in par_espece]

    # ─── Répartition par état de santé ───────────────────────────────
    par_sante = fiches.values('etat_sante').annotate(nb=Count('id'))
    sante_map = {s['etat_sante']: s['nb'] for s in par_sante}
    sante_labels = ['Excellent', 'Bon', 'Moyen', 'Mauvais']
    sante_values = [
        sante_map.get('excellent', 0),
        sante_map.get('bon', 0),
        sante_map.get('moyen', 0),
        sante_map.get('mauvais', 0),
    ]

    # ─── Mortalité par espèce ────────────────────────────────────────
    mort_espece = (
        fiches.values('espece')
              .annotate(mort_moy=Avg('taux_mortalite'))
              .order_by('espece')
    )
    mort_labels = [FicheElevage(espece=e['espece']).get_espece_display() for e in mort_espece]
    mort_values = [round(e['mort_moy'], 2) for e in mort_espece]

    # ─── Évolution temporelle (collectes par mois) ───────────────────
    from django.db.models.functions import TruncMonth
    par_mois = (
        fiches.annotate(mois=TruncMonth('date_collecte'))
              .values('mois')
              .annotate(nb=Count('id'))
              .order_by('mois')
    )
    mois_labels = [str(m['mois'].strftime('%b %Y')) if m['mois'] else '' for m in par_mois]
    mois_values = [m['nb'] for m in par_mois]

    # ─── Taux vaccination ────────────────────────────────────────────
    nb_vaccines = fiches.filter(vaccination=True).count()
    taux_vaccination = round(nb_vaccines / total * 100, 1) if total > 0 else 0

    context = {
        'total': total,
        'agg': agg,
        'taux_vaccination': taux_vaccination,
        'nb_especes': par_espece.count(),

        # Charts JSON
        'chart_especes': json.dumps({
            'labels': espece_labels,
            'counts': espece_counts,
            'effectifs': espece_effectifs,
        }),
        'chart_sante': json.dumps({
            'labels': sante_labels,
            'values': sante_values,
        }),
        'chart_mortalite': json.dumps({
            'labels': mort_labels,
            'values': mort_values,
        }),
        'chart_mois': json.dumps({
            'labels': mois_labels,
            'values': mois_values,
        }),

        'recent': fiches[:5],
    }
    return render(request, 'collecte/dashboard.html', context)


def liste_fiches(request):
    fiches = FicheElevage.objects.all()

    # Filtres
    espece = request.GET.get('espece')
    sante  = request.GET.get('sante')
    region = request.GET.get('region')

    if espece:
        fiches = fiches.filter(espece=espece)
    if sante:
        fiches = fiches.filter(etat_sante=sante)
    if region:
        fiches = fiches.filter(region__icontains=region)

    context = {
        'fiches': fiches,
        'especes': FicheElevage.ESPECE_CHOICES,
        'santes': FicheElevage.SANTE_CHOICES,
        'filtre_espece': espece or '',
        'filtre_sante': sante or '',
        'filtre_region': region or '',
    }
    return render(request, 'collecte/liste.html', context)


def ajouter_fiche(request):
    if request.method == 'POST':
        form = FicheElevageForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Fiche enregistrée avec succès !')
            return redirect('dashboard')
        else:
            messages.error(request, '❌ Veuillez corriger les erreurs ci-dessous.')
    else:
        form = FicheElevageForm()

    return render(request, 'collecte/form_collecte.html', {'form': form, 'titre': 'Nouvelle collecte'})


def modifier_fiche(request, pk):
    fiche = get_object_or_404(FicheElevage, pk=pk)
    if request.method == 'POST':
        form = FicheElevageForm(request.POST, instance=fiche)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Fiche mise à jour avec succès !')
            return redirect('liste_fiches')
    else:
        form = FicheElevageForm(instance=fiche)

    return render(request, 'collecte/form_collecte.html', {'form': form, 'titre': 'Modifier la fiche'})


def supprimer_fiche(request, pk):
    fiche = get_object_or_404(FicheElevage, pk=pk)
    if request.method == 'POST':
        fiche.delete()
        messages.success(request, '🗑️ Fiche supprimée.')
        return redirect('liste_fiches')
    return render(request, 'collecte/confirmer_suppression.html', {'fiche': fiche})


def detail_fiche(request, pk):
    fiche = get_object_or_404(FicheElevage, pk=pk)
    return render(request, 'collecte/detail.html', {'fiche': fiche})


def analyse(request):
    fiches = FicheElevage.objects.all()
    total = fiches.count()

    if total == 0:
        return render(request, 'collecte/analyse.html', {'total': 0})

    # ─── Statistiques descriptives par variable quantitative ─────────
    def stat_desc(valeurs):
        if not valeurs:
            return {}
        return {
            'n':       len(valeurs),
            'min':     round(min(valeurs), 2),
            'max':     round(max(valeurs), 2),
            'moyenne': round(statistics.mean(valeurs), 2),
            'mediane': round(statistics.median(valeurs), 2),
            'ecart_type': round(statistics.stdev(valeurs), 2) if len(valeurs) > 1 else 0,
            'etendue': round(max(valeurs) - min(valeurs), 2),
        }

    effectifs   = list(fiches.values_list('effectif_total', flat=True))
    poids       = list(fiches.values_list('poids_moyen', flat=True))
    mortalites  = list(fiches.values_list('taux_mortalite', flat=True))
    productions = list(fiches.values_list('production_journaliere', flat=True))
    ages        = list(fiches.values_list('age_moyen', flat=True))
    couts       = list(fiches.values_list('cout_alimentation_mensuel', flat=True))
    revenus     = list(fiches.values_list('revenu_mensuel_estime', flat=True))

    # ─── Tableau croisé espèce × état santé ──────────────────────────
    croise = {}
    for espece_code, espece_label in FicheElevage.ESPECE_CHOICES:
        croise[espece_label] = {}
        for sante_code, sante_label in FicheElevage.SANTE_CHOICES:
            croise[espece_label][sante_label] = fiches.filter(
                espece=espece_code, etat_sante=sante_code
            ).count()

    # ─── Corrélation poids ↔ production ─────────────────────────────
    poids_prod = list(fiches.values_list('poids_moyen', 'production_journaliere'))

    context = {
        'total': total,
        'stat_effectif':    stat_desc(effectifs),
        'stat_poids':       stat_desc(poids),
        'stat_mortalite':   stat_desc(mortalites),
        'stat_production':  stat_desc(productions),
        'stat_age':         stat_desc(ages),
        'stat_cout':        stat_desc(couts),
        'stat_revenu':      stat_desc(revenus),
        'croise':           croise,
        'sante_headers':    [s[1] for s in FicheElevage.SANTE_CHOICES],
        'scatter_data':     json.dumps([{'x': p[0], 'y': p[1]} for p in poids_prod]),
    }
    return render(request, 'collecte/analyse.html', context)


def exporter_csv(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="donnees_elevage.csv"'
    response.write('\ufeff')  # BOM pour Excel

    writer = csv.writer(response)
    writer.writerow([
        'Date', 'Éleveur', 'Localité', 'Région', 'Espèce', 'Système',
        'Effectif Total', 'Mâles', 'Femelles', 'Âge Moy (mois)', 'Poids Moy (kg)',
        'État Santé', 'Mortalité (%)', 'Production/Jour', 'Alimentation',
        'Superficie (m²)', 'Vacciné', 'Type Vaccin', 'Maladies',
        'Coût Alim. (FCFA)', 'Revenu Est. (FCFA)', 'Observations'
    ])

    for f in FicheElevage.objects.all():
        writer.writerow([
            f.date_collecte, f.nom_eleveur, f.localite, f.region,
            f.get_espece_display(), f.get_systeme_elevage_display(),
            f.effectif_total, f.effectif_males, f.effectif_femelles,
            f.age_moyen, f.poids_moyen, f.get_etat_sante_display(),
            f.taux_mortalite, f.production_journaliere, f.alimentation,
            f.superficie_m2, 'Oui' if f.vaccination else 'Non', f.type_vaccin,
            f.maladies_observees, f.cout_alimentation_mensuel,
            f.revenu_mensuel_estime, f.observations
        ])

    return response
