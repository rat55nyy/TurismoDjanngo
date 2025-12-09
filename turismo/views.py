from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .services import NodeService
from .patrones import GeminiSingleton, PorNombre, PorRegion, SecurityObserver, PorCiudad, PorTipo
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from .forms import RegistroForm, DestinoForm, ResenaForm
from .clases import Destino, Resena, Notificacion
from django.utils import timezone
from .models import Itinerario

node_service = NodeService() 
observer = SecurityObserver()

#funcion para admin
def es_admin(user):
    return user.is_superuser

def home(request):
    destinos = node_service.obtener_todos()[:3]
    return render(request, "turismo/home.html", {"destinos": destinos})

def destinos_list(request):
    q = request.GET.get("q", "")
    filtro = request.GET.get("filtro", "nombre") 
    orden = request.GET.get("orden", "") 
    
    destinos = node_service.obtener_todos()

    #aquí se usa el strategy
    if q:
        estrategias = {
            'nombre': PorNombre(),
            'region': PorRegion(),
            'ciudad': PorCiudad(),
            'tipo': PorTipo()
        }
        estrategia_seleccionada = estrategias.get(filtro, PorNombre())
        destinos = estrategia_seleccionada.buscar(q, destinos)

    #ordenamiento
    if orden == 'precio_asc':
        destinos = sorted(destinos, key=lambda x: x.precio) 
    elif orden == 'precio_desc':
        destinos = sorted(destinos, key=lambda x: x.precio, reverse=True) 
    elif orden == 'az':
        destinos = sorted(destinos, key=lambda x: x.nombre)

    return render(request, "turismo/destinos_list.html", {
        "destinos": destinos, 
        "q": q,
        "filtro_actual": filtro, 
        "orden_actual": orden
    })

def destino_detail(request, id):
    try:
        data = node_service.obtener_por_id(id)

        if data is None:
            messages.error(request, "Destino no encontrado")
            return redirect('destinos_list')

        if isinstance(data, dict):
            if 'error' in data:
                return redirect('destinos_list')
            destino_obj = Destino.from_json(data)
        else:
            destino_obj = data 

        resenas = node_service.obtener_resenas_por_destino(id)
        form = ResenaForm() 

        if request.method == 'POST':
            if not request.user.is_authenticated:
                return redirect('login')

            form = ResenaForm(request.POST)
            if form.is_valid():
                nueva_resena = {
                    "usuario": request.user.username,
                    "destinoId": id,
                    "puntuacion": form.cleaned_data['puntuacion'],
                    "comentario": form.cleaned_data['comentario'],
                    "fecha": str(timezone.now().date())
                }
                if node_service.crear_resena(nueva_resena):
                    messages.success(request, "¡Comentario agregado!")
                    return redirect('destino_detail', id=id)
                else:
                    messages.error(request, "Error al guardar el comentario")

        return render(request, 'turismo/destino_detail.html', {
            'destino': destino_obj,
            'resenas': resenas,
            'form': form
        })
    except Exception as e:
        print(f"Error en detalle: {e}")
        return redirect('destinos_list')

#crud solo para admins
@user_passes_test(es_admin)#solo para admins
def destino_create(request):
    if request.method == "POST":
        form = DestinoForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data 
            payload = {
                "nombre": data['nombre'],
                "region": data['region'],
                "ciudad": data.get('ciudad', ''),
                "precio": data['precio'],
                "tipo": data['tipo'],
                "descripcion": data['descripcion'],
                "imagen": data.get('imagen', ''),
                "mapaHtml": data.get('mapa_html', '')
            }
            
            try:
                node_service.crear(payload)
            except Exception as e:
                print(f" Error al enviar a Node: {e}")
                messages.error(request, "Error de conexión.")
                return render(request, "turismo/destino_form.html", {"accion": "Nuevo", "form": form})

            node_service.enviar_notificacion(
                titulo="¡Nuevo Destino! 🌟",
                mensaje=f"Ya puedes visitar {data['nombre']} en la región de {data['region']}.",
                tipo="success"
            )
            
            observer.log(request.user.username, "CREAR", f"Destino {data['nombre']}")
            messages.success(request, "Destino creado exitosamente.")
            return redirect("destinos_list")
        else:
            print(" Error de validación:", form.errors)
            messages.error(request, "Corrige los errores.")
    else:
        form = DestinoForm()
    return render(request, "turismo/destino_form.html", {"accion": "Nuevo", "form": form})

@user_passes_test(es_admin)#solo para admins
def destino_edit(request, id):
    destino_data = node_service.obtener_por_id(id)
    
    initial_data = {}
    if hasattr(destino_data, '__dict__'):
        initial_data = destino_data.__dict__.copy()
    elif isinstance(destino_data, dict):
        initial_data = destino_data.copy()
    
    if 'mapaHtml' in initial_data:
        initial_data['mapa_html'] = initial_data['mapaHtml']
    elif hasattr(destino_data, 'mapa_html'):
        initial_data['mapa_html'] = destino_data.mapa_html

    if request.method == "POST":
        form = DestinoForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            
            precio_viejo = int(initial_data.get('precio', 0))
            precio_nuevo = int(data['precio'])
            nombre = data['nombre']

            if precio_nuevo < precio_viejo:
                node_service.enviar_notificacion(
                    titulo="¡Bajan los Precios! 📉",
                    mensaje=f"Aprovecha: El viaje a {nombre} bajó de ${precio_viejo} a ${precio_nuevo}.",
                    tipo="success"
                )
            elif precio_nuevo > precio_viejo:
                node_service.enviar_notificacion(
                    titulo="Actualización de Tarifas ⚠️",
                    mensaje=f"El precio de {nombre} se ha actualizado a ${precio_nuevo}.",
                    tipo="warning"
                )

            payload = {
                "nombre": nombre,
                "region": data['region'],
                "ciudad": data.get('ciudad', ''),
                "precio": precio_nuevo,
                "tipo": data['tipo'],
                "descripcion": data['descripcion'],
                "imagen": data.get('imagen', ''),
                "mapaHtml": data.get('mapa_html', '')
            }
            
            node_service.actualizar(id, payload)
            observer.log(request.user.username, "EDITAR", f"ID {id} - {nombre}")
            messages.success(request, "Destino actualizado.")
            return redirect("destinos_list")
    else:
        form = DestinoForm(initial=initial_data)
    
    return render(request, "turismo/destino_form.html", {"accion": "Editar", "form": form})

@user_passes_test(es_admin) #para que solo puedan admins
def destino_delete(request, id):
    destino = node_service.obtener_por_id(id)
    nombre = getattr(destino, 'nombre', 'Destino desconocido')

    node_service.eliminar(id)
    
    node_service.enviar_notificacion(
        titulo="Destino No Disponible ⛔",
        mensaje=f"Lamentamos informar que {nombre} ya no forma parte de nuestras rutas.",
        tipo="danger"
    )

    observer.log(request.user.username, "ELIMINAR", f"ID {id} - {nombre}")
    messages.warning(request, "Destino eliminado.")
    return redirect("destinos_list")

#chat y demas
def chat_view(request):
    respuesta_ia = None
    if request.method == 'POST':
        user_pregunta = request.POST.get('pregunta')
        if user_pregunta:
            bot = GeminiSingleton() 
            respuesta_ia = bot.responder(user_pregunta)
    return render(request, 'turismo/chat.html', {'respuesta': respuesta_ia})

def registro(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home') 
    else:
        form = RegistroForm()
    return render(request, 'turismo/registro.html', {'form': form})

@login_required
def itinerario_view(request):
    items_db = Itinerario.objects.filter(usuario=request.user)
    mi_plan = []
    total_precio = 0

    for item in items_db:
        data_destino = node_service.obtener_por_id(item.destino_id)
        if data_destino:
            precio = getattr(data_destino, 'precio', 0)
            mi_plan.append({
                'db_id': item.id, 
                'destino': data_destino,
                'fecha': item.fecha_viaje
            })
            total_precio += precio

    return render(request, "turismo/itinerario.html", {
        "mi_plan": mi_plan,
        "total": total_precio
    })

@login_required
def agregar_al_itinerario(request, id_destino):
    existe = Itinerario.objects.filter(usuario=request.user, destino_id=id_destino).exists()
    if not existe:
        Itinerario.objects.create(usuario=request.user, destino_id=id_destino)
        messages.success(request, "¡Destino agregado a tu plan de viaje!")
    else:
        messages.info(request, "Este destino ya está en tu itinerario.")
    return redirect('destinos_list')

@login_required
def eliminar_del_itinerario(request, id_item):
    item = Itinerario.objects.get(id=id_item, usuario=request.user)
    item.delete()
    messages.warning(request, "Destino eliminado del plan.")
    return redirect('itinerario_view')

def actualizaciones_view(request):
    avisos = node_service.obtener_notificaciones()
    return render(request, "turismo/actualizaciones.html", {"avisos": avisos})