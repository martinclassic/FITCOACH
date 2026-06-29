from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import EntrenadorAlumno, Rutina, EjercicioDeRutina, WorkoutLog, ExerciseLog
from .forms import FormularioRegistro, FormularioAgregarAlumno, FormularioRutina, FormularioEjercicioDeRutina, FormularioSesion, FormularioExerciseLog
from django.db.models import Avg
import json


def inicio(request):
    return render(request, 'core/inicio.html')


def registro(request):
    if request.method == 'POST':
        form = FormularioRegistro(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = FormularioRegistro()
    return render(request, 'core/registro.html', {'form': form})


def cerrar_sesion(request):
    logout(request)
    return redirect('inicio')


@login_required
def dashboard(request):
    perfil = request.user.perfil
    return render(request, 'core/dashboard.html', {'perfil': perfil})


@login_required
def lista_alumnos(request):
    if request.user.perfil.rol != 'entrenador':
        return redirect('dashboard')

    relaciones = EntrenadorAlumno.objects.filter(
        entrenador=request.user
    ).select_related('alumno', 'alumno__perfil')

    form = FormularioAgregarAlumno()

    if request.method == 'POST':
        form = FormularioAgregarAlumno(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            alumno = User.objects.get(username=username)
            EntrenadorAlumno.objects.get_or_create(
                entrenador=request.user,
                alumno=alumno
            )
            return redirect('lista_alumnos')

    return render(request, 'core/alumnos.html', {
        'relaciones': relaciones,
        'form': form,
    })


@login_required
def eliminar_alumno(request, alumno_id):
    if request.user.perfil.rol != 'entrenador':
        return redirect('dashboard')

    EntrenadorAlumno.objects.filter(
        entrenador=request.user,
        alumno_id=alumno_id
    ).delete()

    return redirect('lista_alumnos')


@login_required
def lista_rutinas(request):
    if request.user.perfil.rol != 'entrenador':
        return redirect('dashboard')

    rutinas = Rutina.objects.filter(
        entrenador=request.user
    ).select_related('alumno')

    form = FormularioRutina(entrenador=request.user)

    if request.method == 'POST':
        form = FormularioRutina(request.user, request.POST)
        if form.is_valid():
            rutina = form.save(commit=False)
            rutina.entrenador = request.user
            rutina.save()
            return redirect('detalle_rutina', rutina_id=rutina.id)

    return render(request, 'core/rutinas.html', {
        'rutinas': rutinas,
        'form': form,
    })


@login_required
def detalle_rutina(request, rutina_id):
    rutina = Rutina.objects.get(id=rutina_id, entrenador=request.user)
    ejercicios = rutina.ejercicios.select_related('ejercicio')
    form = FormularioEjercicioDeRutina()

    if request.method == 'POST':
        form = FormularioEjercicioDeRutina(request.POST)
        if form.is_valid():
            ejercicio_rutina = form.save(commit=False)
            ejercicio_rutina.rutina = rutina
            ejercicio_rutina.save()
            return redirect('detalle_rutina', rutina_id=rutina.id)

    return render(request, 'core/detalle_rutina.html', {
        'rutina': rutina,
        'ejercicios': ejercicios,
        'form': form,
    })


@login_required
def eliminar_ejercicio_rutina(request, ejercicio_id):
    ejercicio = EjercicioDeRutina.objects.get(id=ejercicio_id)
    rutina_id = ejercicio.rutina.id
    ejercicio.delete()
    return redirect('detalle_rutina', rutina_id=rutina_id)


@login_required
def mi_rutina(request):
    if request.user.perfil.rol != 'alumno':
        return redirect('dashboard')

    rutina = Rutina.objects.filter(
        alumno=request.user,
        activa=True
    ).first()

    ejercicios = rutina.ejercicios.select_related('ejercicio') if rutina else []

    return render(request, 'core/mi_rutina.html', {
        'rutina': rutina,
        'ejercicios': ejercicios,
    })


@login_required
def registrar_sesion(request, rutina_id):
    if request.user.perfil.rol != 'alumno':
        return redirect('dashboard')

    rutina = Rutina.objects.get(id=rutina_id, alumno=request.user)
    ejercicios = rutina.ejercicios.select_related('ejercicio')

    if request.method == 'POST':
        form_sesion = FormularioSesion(request.POST)
        if form_sesion.is_valid():
            sesion = form_sesion.save(commit=False)
            sesion.alumno = request.user
            sesion.rutina = rutina
            sesion.save()

            for ej in ejercicios:
                peso = request.POST.get(f'peso_{ej.id}')
                reps = request.POST.get(f'reps_{ej.id}')
                series = request.POST.get(f'series_{ej.id}')
                comentario = request.POST.get(f'comentario_{ej.id}', '')

                if peso and reps and series:
                    ExerciseLog.objects.create(
                        sesion=sesion,
                        ejercicio_rutina=ej,
                        peso_kg=float(peso),
                        repeticiones_hechas=int(reps),
                        series_hechas=int(series),
                        comentario=comentario
                    )

            return redirect('historial')

    else:
        form_sesion = FormularioSesion()

    return render(request, 'core/registrar_sesion.html', {
        'rutina': rutina,
        'ejercicios': ejercicios,
        'form_sesion': form_sesion,
    })


@login_required
def historial(request):
    if request.user.perfil.rol != 'alumno':
        return redirect('dashboard')

    sesiones = WorkoutLog.objects.filter(
        alumno=request.user
    ).prefetch_related('ejercicios_log__ejercicio_rutina__ejercicio').order_by('-fecha')

    return render(request, 'core/historial.html', {
        'sesiones': sesiones,
    })


@login_required
def progreso(request):
    if request.user.perfil.rol != 'alumno':
        return redirect('dashboard')

    logs = ExerciseLog.objects.filter(
        sesion__alumno=request.user
    ).select_related(
        'ejercicio_rutina__ejercicio', 'sesion'
    ).order_by('sesion__fecha')

    datos_por_ejercicio = {}
    for log in logs:
        nombre = log.ejercicio_rutina.ejercicio.nombre
        if nombre not in datos_por_ejercicio:
            datos_por_ejercicio[nombre] = {'fechas': [], 'pesos': []}
        fecha_str = log.sesion.fecha.strftime('%d/%m/%Y')
        if fecha_str not in datos_por_ejercicio[nombre]['fechas']:
            datos_por_ejercicio[nombre]['fechas'].append(fecha_str)
            datos_por_ejercicio[nombre]['pesos'].append(log.peso_kg)

    return render(request, 'core/progreso.html', {
        'datos_json': json.dumps(datos_por_ejercicio),
        'ejercicios': list(datos_por_ejercicio.keys()),
    })