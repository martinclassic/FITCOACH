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
    path('alumnos/eliminar/<int:alumno_id>/', views.eliminar_alumno, name='eliminar_alumno'),
    path('rutinas/', views.lista_rutinas, name='lista_rutinas'),                                            # ← nuevo
    path('rutinas/<int:rutina_id>/', views.detalle_rutina, name='detalle_rutina'),                         # ← nuevo
    path('rutinas/ejercicio/<int:ejercicio_id>/eliminar/', views.eliminar_ejercicio_rutina, name='eliminar_ejercicio_rutina'),  # ← nuevo
    path('mi-rutina/', views.mi_rutina, name='mi_rutina'),
    path('registrar-sesion/<int:rutina_id>/', views.registrar_sesion, name='registrar_sesion'),
    path('historial/', views.historial, name='historial'),
    path('progreso/', views.progreso, name='progreso'),
]
