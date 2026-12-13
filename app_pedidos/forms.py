
from django import forms

from .models import Pedido


# Formulario para finalizar una compra o confirmar reservas.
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
                    "placeholder": "Indicaciones adicionales",
                }
            ),
        }

    def __init__(self, *args, requiere_direccion=True, **kwargs):
        super().__init__(*args, **kwargs)

        # La dirección solamente es obligatoria
        # cuando el carrito contiene productos.
        self.fields["direccion_entrega"].required = requiere_direccion

        if not requiere_direccion:
            self.fields["direccion_entrega"].help_text = (
                "No necesitas dirección de entrega para reservar un servicio."
            )
