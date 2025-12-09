import os
import google.generativeai as genai
from dotenv import load_dotenv
from .clases import Destino, Resena, Notificacion  


load_dotenv()

#patron singleton

class GeminiSingleton:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(GeminiSingleton, cls).__new__(cls)
            api_key = os.getenv("GOOGLE_API_KEY")
            
            if api_key:
                genai.configure(api_key=api_key)
                cls._instance.model = genai.GenerativeModel('gemini-2.5-flash')
            else:
                cls._instance.model = None
        return cls._instance

    def responder(self, mensaje):
        if not hasattr(self, 'model') or not self.model: 
            return "Error de configuración API Key"
        try:
            contexto = """
            Instrucciones: Actúa EXCLUSIVAMENTE como un guía turístico experto en Chile llamado "TurismoBot".
            
            Tus reglas son:
            1. Solo responde preguntas relacionadas con turismo, viajes, destinos, cultura y gastronomía dentro de Chile.
            2. Si el usuario te pregunta sobre programación, matemáticas, política, ingeniería de software o cualquier tema que NO sea turismo en Chile, debes responder amablemente: "Lo siento, soy un guía turístico y solo puedo ayudarte con destinos en Chile 🇨🇱."
            3. Sé breve, amable y entusiasta.
            
            Pregunta del usuario: 
            """
            

            response = self.model.generate_content(contexto + mensaje)
            return response.text
        except Exception as e:
            return f"Lo siento, hubo un error de conexión con la IA: {str(e)}"

#patron strategy
class BusquedaStrategy:
    def buscar(self, query, lista_objetos): pass

class PorNombre(BusquedaStrategy):
    def buscar(self, query, lista_objetos):
        return [d for d in lista_objetos if query.lower() in d.nombre.lower()]

class PorRegion(BusquedaStrategy):
    def buscar(self, query, lista_objetos):
        return [d for d in lista_objetos if query.lower() in d.region.lower()]

class PorCiudad(BusquedaStrategy):
    def buscar(self, query, lista_objetos):
        return [d for d in lista_objetos if query.lower() in d.ciudad.lower()]

class PorTipo(BusquedaStrategy):
    def buscar(self, query, lista_objetos):
        return [d for d in lista_objetos if query.lower() in d.tipo.lower()]

#patron observer
class SecurityObserver:
    def log(self, usuario, accion, detalle):
        # Aquí podrías guardar en base de datos también para cumplir Ley 21.459
        print(f"!!! AUDITORIA [Usuario: {usuario}] -> {accion}: {detalle}")

#patron factory
class DataFactory:
    """
    Fábrica que centraliza la creación de objetos a partir de datos crudos (JSON).
    Esto desacopla la lógica de creación de la lógica de negocio.
    """
    @staticmethod
    def crear_objeto(tipo, data):
        if tipo == "destino":
            return Destino.from_json(data)
        elif tipo == "resena":
            return Resena.from_json(data)
        elif tipo == "notificacion":
            return Notificacion.from_json(data)
        else:
            return None