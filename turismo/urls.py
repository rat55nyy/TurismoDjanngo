from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name='home'),
    
    #Destinos
    path('destinos/', views.destinos_list, name='destinos_list'),
    path('destinos/nuevo/', views.destino_create, name='destino_create'),
    path('destinos/<str:id>/editar/', views.destino_edit, name='destino_edit'),
    path('destinos/<str:id>/eliminar/', views.destino_delete, name='destino_delete'),
    path('destinos/<str:id>/detalle/', views.destino_detail, name='destino_detail'),

    #Registro y Login
    path('registro/', views.registro, name='registro'),
    path('login/', auth_views.LoginView.as_view(
        template_name='turismo/login.html', 
        redirect_authenticated_user=True 
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'), 

    #Chat
    path('chat/', views.chat_view, name='chat'),

    #Itinerario
    path('mi-itinerario/', views.itinerario_view, name='itinerario_view'),
    path('mi-itinerario/agregar/<str:id_destino>/', views.agregar_al_itinerario, name='agregar_itinerario'),
    path('mi-itinerario/eliminar/<int:id_item>/', views.eliminar_del_itinerario, name='eliminar_itinerario'),

    path('actualizaciones/', views.actualizaciones_view, name='actualizaciones'),
]