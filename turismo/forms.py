from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

#Registro
class RegistroForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control', 
        'placeholder': 'Correo Electrónico'
    }))
    
    class Meta:
        model = User
        fields = ['username', 'email']
    
    def __init__(self, *args, **kwargs):
        super(RegistroForm, self).__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Nombre de Usuario'})
        if 'email' in self.fields:
            self.fields['email'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Correo Electrónico'})
        if 'password1' in self.fields:
            self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Contraseña'})
        if 'password2' in self.fields:
            self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirmar Contraseña'})

#Destino
class DestinoForm(forms.Form):
    nombre = forms.CharField(max_length=100, label="Nombre del Destino", widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Torres del Paine'}))
    region = forms.CharField(max_length=100, label="Región", widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Magallanes'}))
    ciudad = forms.CharField(max_length=100, label="Ciudad", required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Puerto Natales'}))
    precio = forms.IntegerField(label="Precio (CLP)", widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ej: 50000'}))
    tipo = forms.CharField(max_length=50, label="Tipo de Turismo", widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Aventura, Relax'}))
    imagen = forms.URLField(label="URL de la Imagen", required=False, widget=forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://ejemplo.com/foto.jpg'}))
    descripcion = forms.CharField(label="Descripción", widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Detalles del viaje...'}))
    mapa_html = forms.CharField(label="Mapa (Google Maps Embed)", required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Pega aquí el código <iframe...> de Google Maps'}))

#Reseña
class ResenaForm(forms.Form):
    puntuacion = forms.ChoiceField(
        label="Calificación",
        choices=[(5, '⭐⭐⭐⭐⭐ Excelente'), (4, '⭐⭐⭐⭐ Muy bueno'), (3, '⭐⭐⭐ Regular'), (2, '⭐⭐ Malo'), (1, '⭐ Pésimo')],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    comentario = forms.CharField(
        label="Tu opinión",
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Cuéntanos tu experiencia...'})
    )