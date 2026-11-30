from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Producto, Categoria


class RegistroClienteForm(UserCreationForm):
    nombre_completo = forms.CharField(
        max_length=150,
        required=True,
        label="Nombre Completo",
        widget=forms.TextInput(attrs={'placeholder': 'Tu nombre completo'})
    )
    email = forms.EmailField(
        required=True,
        label="Correo Electrónico",
        widget=forms.EmailInput(attrs={'placeholder': 'correo@ejemplo.com'})
    )
    telefono = forms.CharField(
        max_length=20,
        required=False,
        label="Teléfono (WhatsApp)",
        widget=forms.TextInput(attrs={'placeholder': '7711234567'})
    )

    class Meta:
        model = User
        fields = ('username', 'nombre_completo', 'email', 'telefono', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        partes = self.cleaned_data['nombre_completo'].strip().split(' ', 1)
        user.first_name = partes[0]
        user.last_name = partes[1] if len(partes) > 1 else ''
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            perfil = user.perfil
            perfil.telefono = self.cleaned_data.get('telefono', '')
            perfil.save()
        return user


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = [
            'nombre', 'categoria', 'descripcion', 'precio',
            'imagen', 'es_contable', 'stock', 'disponible', 'destacado'
        ]
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
        }


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion', 'orden']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 2}),
        }