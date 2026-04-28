from django import forms
from .models import FicheElevage


class FicheElevageForm(forms.ModelForm):

    class Meta:
        model = FicheElevage
        exclude = ['created_at']
        widgets = {
            'date_collecte': forms.DateInput(attrs={
                'type': 'date', 'class': 'form-input'
            }),
            'nom_eleveur': forms.TextInput(attrs={
                'class': 'form-input', 'placeholder': 'Nom complet de l\'éleveur'
            }),
            'localite': forms.TextInput(attrs={
                'class': 'form-input', 'placeholder': 'Ex: Mimboman, Yaoundé'
            }),
            'region': forms.TextInput(attrs={
                'class': 'form-input', 'placeholder': 'Ex: Centre, Littoral...'
            }),
            'espece': forms.Select(attrs={'class': 'form-input'}),
            'systeme_elevage': forms.Select(attrs={'class': 'form-input'}),
            'effectif_total': forms.NumberInput(attrs={
                'class': 'form-input', 'min': 0
            }),
            'effectif_males': forms.NumberInput(attrs={
                'class': 'form-input', 'min': 0
            }),
            'effectif_femelles': forms.NumberInput(attrs={
                'class': 'form-input', 'min': 0
            }),
            'age_moyen': forms.NumberInput(attrs={
                'class': 'form-input', 'min': 0, 'step': '0.1',
                'placeholder': 'En mois'
            }),
            'poids_moyen': forms.NumberInput(attrs={
                'class': 'form-input', 'min': 0, 'step': '0.01',
                'placeholder': 'En kg'
            }),
            'etat_sante': forms.Select(attrs={'class': 'form-input'}),
            'taux_mortalite': forms.NumberInput(attrs={
                'class': 'form-input', 'min': 0, 'max': 100, 'step': '0.1'
            }),
            'production_journaliere': forms.NumberInput(attrs={
                'class': 'form-input', 'min': 0, 'step': '0.1'
            }),
            'alimentation': forms.TextInput(attrs={
                'class': 'form-input', 'placeholder': 'Ex: Maïs, Son de blé, Aliment complet...'
            }),
            'superficie_m2': forms.NumberInput(attrs={
                'class': 'form-input', 'min': 0, 'step': '0.1'
            }),
            'vaccination': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
            'type_vaccin': forms.TextInput(attrs={
                'class': 'form-input', 'placeholder': 'Ex: Newcastle, Gumboro...'
            }),
            'maladies_observees': forms.TextInput(attrs={
                'class': 'form-input', 'placeholder': 'Maladies ou symptômes constatés'
            }),
            'cout_alimentation_mensuel': forms.NumberInput(attrs={
                'class': 'form-input', 'min': 0, 'step': '100'
            }),
            'revenu_mensuel_estime': forms.NumberInput(attrs={
                'class': 'form-input', 'min': 0, 'step': '100'
            }),
            'observations': forms.Textarea(attrs={
                'class': 'form-input', 'rows': 3,
                'placeholder': 'Remarques, commentaires complémentaires...'
            }),
        }
