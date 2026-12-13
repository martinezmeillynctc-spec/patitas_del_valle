
from django import forms

from .models import Mascota


class MascotaForm(forms.ModelForm):

    class Meta:
        model = Mascota

        fields = [
            'nombre',
            'especie',
            'raza',
            'edad_anios',
            'sexo',
            'observaciones',
            'imagen',
        ]

        labels = {
            'nombre': 'Nombre de la mascota',
            'especie': 'Especie',
            'raza': 'Raza',
            'edad_anios': 'Edad en años',
            'sexo': 'Sexo',
            'observaciones': 'Observaciones',
            'imagen': 'Fotografía de la mascota',
        }

        widgets = {
            'observaciones': forms.Textarea(
                attrs={'rows': 4}
            ),
            'imagen': forms.ClearableFileInput(
                attrs={'accept': 'image/*'}
            ),
        }

    def clean_edad_anios(self):
        edad = self.cleaned_data['edad_anios']

        if edad < 0:
            raise forms.ValidationError(
                'La edad no puede ser negativa.'
            )

        if edad > 50:
            raise forms.ValidationError(
                'La edad no puede superar los 50 años.'
            )

        return edad
