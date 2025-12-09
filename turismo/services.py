import requests
from .clases import Destino, Resena, Notificacion
from .patrones import DataFactory 
from django.utils import timezone


NODE_API_URL = "http://localhost:4000/api" 

class NodeService:
    def __init__(self):
        self.url = NODE_API_URL

    #destinos funciones
    def obtener_todos(self):
        try:
            response = requests.get(f"{self.url}/destinos")
            if response.status_code == 200:
                return [DataFactory.crear_objeto("destino", item) for item in response.json()]
            return []
        except Exception as e:
            print(f"Error conectando con Node: {e}")
            return []

    def obtener_por_id(self, id):
        try:
            response = requests.get(f"{self.url}/destinos/{id}")
            if response.status_code == 200:
                # USO DE FACTORY
                return DataFactory.crear_objeto("destino", response.json())
            return None
        except:
            return None

    def crear(self, data):
        try:
            requests.post(f"{self.url}/destinos", json=data)
        except: pass

    def actualizar(self, id, data):
        try:
            requests.put(f"{self.url}/destinos/{id}", json=data)
        except: pass

    def eliminar(self, id):
        try:
            requests.delete(f"{self.url}/destinos/{id}")
        except: pass

    #reseñas funciones
    def obtener_resenas_por_destino(self, destino_id):
        try:
            response = requests.get(f"{self.url}/resenas/destino/{destino_id}")
            if response.status_code == 200:
                data = response.json()
                return [DataFactory.crear_objeto("resena", item) for item in data]
            return []
        except Exception as e:
            print(f"Error trayendo reseñas: {e}")
            return []

    def crear_resena(self, data):
        try:
            response = requests.post(f"{self.url}/resenas", json=data)
            return response.status_code in [200, 201]
        except Exception as e:
            print(f"Error creando reseña: {e}")
            return False
        

    def obtener_notificaciones(self):
        try:
            response = requests.get(f"{self.url}/notificaciones")
            if response.status_code == 200:
                #aquí se usa el factory
                return [DataFactory.crear_objeto("notificacion", item) for item in response.json()]
            return []
        except Exception as e:
            print(f"Error trayendo notificaciones: {e}")
            return []

    def enviar_notificacion(self, titulo, mensaje, tipo="info"):
        """
        Envía una alerta a Node para que la guarde en Firebase.
        Tipos: 'success' (verde), 'danger' (rojo), 'info' (azul), 'warning' (amarillo)
        """
        payload = {
            "titulo": titulo,
            "mensaje": mensaje,
            "tipo": tipo,
            "fecha": str(timezone.now()) 
        }
        try:
            requests.post(f"{self.url}/notificaciones", json=payload)
        except Exception as e:
            print(f"Error enviando notificación: {e}")