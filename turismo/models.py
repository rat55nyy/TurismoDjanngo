from django.db import models
from django.contrib.auth.models import User

#destino
class Destino(models.Model):
    nombre = models.CharField(max_length=100)
    region = models.CharField(max_length=100)
    precio = models.IntegerField()
    tipo = models.CharField(max_length=50)
    descripcion = models.TextField()
    imagen = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.nombre

#modelo para seguridad y auditoría (Cumplimiento Ley 21.459)
class AuditoriaLog(models.Model):
    usuario = models.CharField(max_length=100)
    accion = models.CharField(max_length=50)
    detalle = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.fecha} - {self.usuario} - {self.accion}"
    
class Itinerario(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    destino_id = models.CharField(max_length=100) 
    fecha_viaje = models.DateField(null=True, blank=True)
    
    class Meta:
        unique_together = ('usuario', 'destino_id') 

    def __str__(self):
        return f"{self.usuario.username} -> {self.destino_id}"