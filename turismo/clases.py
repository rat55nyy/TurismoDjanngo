class Destino:
    def __init__(self, id_destino, nombre, region, precio, tipo, descripcion, imagen="", mapa_html="", ciudad=""):
        self.id = id_destino
        self.nombre = nombre
        self.region = region
        self.ciudad = ciudad
        self.precio = precio
        self.tipo = tipo
        self.descripcion = descripcion
        self.imagen = imagen
        self.mapa_html = mapa_html 

    @staticmethod
    def from_json(data):

        return Destino(
            id_destino=data.get('id') or data.get('_id'),
            nombre=data.get('nombre'),
            region=data.get('region'),
            ciudad=data.get('ciudad', ''),
            precio=int(data.get('precio', 0)),
            tipo=data.get('tipo'),
            descripcion=data.get('descripcion'),
            imagen=data.get('imagen', ''),       
            mapa_html=data.get('mapaHtml', '')  
        )

class Resena:
    def __init__(self, id_resena, usuario, destino_id, puntuacion, comentario, fecha=""):
        self.id = id_resena
        self.usuario = usuario
        self.destino_id = destino_id
        self.puntuacion = puntuacion
        self.comentario = comentario
        self.fecha = fecha

    @staticmethod
    def from_json(data):
        return Resena(
            id_resena=data.get('id') or data.get('_id'),
            usuario=data.get('usuario', 'Anónimo'),
            destino_id=data.get('destinoId'),
            puntuacion=int(data.get('puntuacion', 0)),
            comentario=data.get('comentario', ''),
            fecha=data.get('fecha', '')
        )
    
class Notificacion:
    def __init__(self, id_notif, titulo, mensaje, tipo, fecha=""):
        self.id = id_notif
        self.titulo = titulo
        self.mensaje = mensaje
        self.tipo = tipo 
        self.fecha = fecha

    @staticmethod
    def from_json(data):
        return Notificacion(
            id_notif=data.get('id') or data.get('_id'),
            titulo=data.get('titulo', ''),
            mensaje=data.get('mensaje', ''),
            tipo=data.get('tipo', 'info'),
            fecha=data.get('fecha', '')
        )