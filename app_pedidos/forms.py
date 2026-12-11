
from django import forms

from .models import Pedido


# Formulario para finalizar una compra.
class PedidoForm(forms.ModelForm):

    class Meta:
        model = Pedido

        fields = [
            "direccion_entrega",
            "metodo_pago",
            "notas",
        ]

        labels = {
            "direccion_entrega": "Dirección de entrega",
            "metodo_pago": "Método de pago",
            "notas": "Notas adicionales",
        }

        widgets = {
            "direccion_entrega": forms.TextInput(
                attrs={
                    "placeholder": "Ingresa tu dirección de entrega",
                }
            ),
            "metodo_pago": forms.Select(),
            "notas": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Indicaciones adicionales para la entrega",
                }
            ),
        }
