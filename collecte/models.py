from django.db import models

class FicheElevage(models.Model):

    ESPECE_CHOICES = [
        ('poulet', 'Poulet'),
        ('canard', 'Canard'),
        ('dinde', 'Dinde'),
        ('lapin', 'Lapin'),
        ('porc', 'Porc'),
        ('bovin', 'Bovin / Vache'),
        ('ovin', 'Ovin / Mouton'),
        ('caprin', 'Caprin / Chèvre'),
        ('caille', 'Caille'),
        ('pigeon', 'Pigeon'),
        ('autre', 'Autre'),
    ]

    SANTE_CHOICES = [
        ('excellent', 'Excellent'),
        ('bon', 'Bon'),
        ('moyen', 'Moyen'),
        ('mauvais', 'Mauvais'),
    ]

    SYSTEME_CHOICES = [
        ('intensif', 'Élevage Intensif'),
        ('semi_intensif', 'Semi-Intensif'),
        ('extensif', 'Élevage Extensif / Traditionnel'),
    ]

    # Identification
    date_collecte       = models.DateField(verbose_name="Date de collecte")
    nom_eleveur         = models.CharField(max_length=150, verbose_name="Nom de l'éleveur")
    localite            = models.CharField(max_length=150, verbose_name="Localité / Village")
    region              = models.CharField(max_length=100, verbose_name="Région", default="Centre")

    # Données sur l'espèce
    espece              = models.CharField(max_length=50, choices=ESPECE_CHOICES, verbose_name="Espèce animale")
    systeme_elevage     = models.CharField(max_length=30, choices=SYSTEME_CHOICES, verbose_name="Système d'élevage")
    effectif_total      = models.PositiveIntegerField(verbose_name="Effectif total")
    effectif_males      = models.PositiveIntegerField(default=0, verbose_name="Dont mâles")
    effectif_femelles   = models.PositiveIntegerField(default=0, verbose_name="Dont femelles")

    # Paramètres zootechniques
    age_moyen           = models.FloatField(verbose_name="Âge moyen (en mois)")
    poids_moyen         = models.FloatField(verbose_name="Poids moyen (en kg)")
    etat_sante          = models.CharField(max_length=20, choices=SANTE_CHOICES, verbose_name="État de santé général")
    taux_mortalite      = models.FloatField(default=0.0, verbose_name="Taux de mortalité (%)")

    # Production
    production_journaliere  = models.FloatField(default=0.0, verbose_name="Production journalière (œufs / litres / kg)")
    alimentation            = models.CharField(max_length=250, verbose_name="Type d'alimentation")
    superficie_m2           = models.FloatField(default=0.0, verbose_name="Superficie du parc (m²)")

    # Santé & Prévention
    vaccination             = models.BooleanField(default=False, verbose_name="Vaccination effectuée ?")
    type_vaccin             = models.CharField(max_length=200, blank=True, verbose_name="Type de vaccin utilisé")
    maladies_observees      = models.CharField(max_length=300, blank=True, verbose_name="Maladies / Symptômes observés")

    # Données économiques
    cout_alimentation_mensuel   = models.FloatField(default=0.0, verbose_name="Coût alimentation mensuel (FCFA)")
    revenu_mensuel_estime       = models.FloatField(default=0.0, verbose_name="Revenu mensuel estimé (FCFA)")

    observations    = models.TextField(blank=True, verbose_name="Observations complémentaires")
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_collecte']
        verbose_name = "Fiche d'élevage"
        verbose_name_plural = "Fiches d'élevage"

    def __str__(self):
        return f"{self.nom_eleveur} — {self.get_espece_display()} — {self.date_collecte}"

    @property
    def ratio_sexe(self):
        if self.effectif_males + self.effectif_femelles > 0:
            return round(self.effectif_males / (self.effectif_males + self.effectif_femelles) * 100, 1)
        return 0

    @property
    def rentabilite(self):
        if self.cout_alimentation_mensuel > 0:
            return round((self.revenu_mensuel_estime - self.cout_alimentation_mensuel) / self.cout_alimentation_mensuel * 100, 1)
        return 0
