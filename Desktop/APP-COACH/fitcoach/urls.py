from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.inicio, name='inicio'),
    path('registro/', views.registro, name='registro'),
    path('login/', auth_views.LoginView.as_view(
        template_name='core/login.html'
    ), name='login'),
    path('logout/', views.cerrar_sesion, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('alumnos/', views.lista_alumnos, name='lista_alumnos'),
    path('alumnos/<int:alumno_id>/', views.detalle_alumno, name='detalle_alumno'),
    path('alumnos/eliminar/<int:alumno_id>/', views.eliminar_alumno, name='eliminar_alumno'),
    path('rutinas/', views.lista_rutinas, name='lista_rutinas'),
    

path(
    'rutinas/<int:rutina_id>/',
    views.detalle_rutina,
    name='detalle_rutina'
),

path(
    'rutinas/<int:rutina_id>/editar/',
    views.editar_rutina,
    name='editar_rutina'
),

path(
    'rutinas/<int:rutina_id>/eliminar/',
    views.eliminar_rutina,
    name='eliminar_rutina'
),

path(
    'rutinas/<int:rutina_id>/estado/',
    views.cambiar_estado_rutina,
    name='cambiar_estado_rutina'
),

path(
    'rutinas/ejercicio/<int:ejercicio_id>/editar/',
    views.editar_ejercicio_rutina,
    name='editar_ejercicio_rutina'
),

path(
    'rutinas/ejercicio/<int:ejercicio_id>/subir/',
    views.subir_ejercicio_rutina,
    name='subir_ejercicio_rutina'
),

path(
    'rutinas/ejercicio/<int:ejercicio_id>/bajar/',
    views.bajar_ejercicio_rutina,
    name='bajar_ejercicio_rutina'
),

path(
    'rutinas/ejercicio/<int:ejercicio_id>/eliminar/',
    views.eliminar_ejercicio_rutina,
    name='eliminar_ejercicio_rutina'
),
path('mi-rutina/', views.mi_rutina, name='mi_rutina'),

path(
    'mi-rutina/',
    views.mi_rutina,
    name='mi_rutina'
),

path(
    'registrar-sesion/<int:rutina_id>/',
    views.registrar_sesion,
    name='registrar_sesion'
),

path(
    'historial/',
    views.historial,
    name='historial'
),

path(
    'progreso/',
    views.progreso,
    name='progreso'
),
]
