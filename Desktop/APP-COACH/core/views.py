from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User

from .forms import (
    FormularioRegistro,
    FormularioAgregarAlumno,
    FormularioRutina,
    FormularioEjercicioDeRutina,
    FormularioSesion,
    FormularioExerciseLog,
    FormularioDatosFisicos,
    FormularioHistorialFisico,
)

from .models import (
    EntrenadorAlumno,
    Rutina,
    EjercicioDeRutina,
    WorkoutLog,
    ExerciseLog,
    DatosFisicos,
    HistorialFisico,
)


import json


# =========================================================
# INICIO
# =========================================================

def inicio(request):
    return render(request, 'core/inicio.html')


# =========================================================
# REGISTRO
# =========================================================

def registro(request):
    if request.method == 'POST':
        print("--- DATOS RECIBIDOS EN POST ---")
        print(request.POST) # Imprime los datos que envía el navegador
        
        form = FormularioRegistro(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            print("¡USUARIO CREADO EXITOSAMENTE!")
            return redirect('inicio') # O la ruta principal a la que rediriges
        else:
            print("--- ERRORES DEL FORMULARIO ---")
            print(form.errors) # Imprime exactamente qué campo falló
    else:
        form = FormularioRegistro()

    return render(request, 'core/registro.html', {'form': form})

# =========================================================
# CERRAR SESIÓN
# =========================================================

def cerrar_sesion(request):

    logout(request)

    return redirect('inicio')


# =========================================================
# DASHBOARD
# =========================================================

@login_required
def dashboard(request):

    perfil = request.user.perfil

    return render(request, 'core/dashboard.html', {
        'perfil': perfil
    })


# =========================================================
# LISTA DE ALUMNOS
# =========================================================

@login_required
def lista_alumnos(request):

    if request.user.perfil.rol != 'entrenador':
        return redirect('dashboard')

    relaciones = EntrenadorAlumno.objects.filter(
        entrenador=request.user
    ).select_related(
        'alumno',
        'alumno__perfil'
    )

    form = FormularioAgregarAlumno()

    if request.method == 'POST':

        form = FormularioAgregarAlumno(request.POST)

        if form.is_valid():

            username = form.cleaned_data['username']

            alumno = User.objects.get(
                username=username
            )

            EntrenadorAlumno.objects.get_or_create(
                entrenador=request.user,
                alumno=alumno
            )

            return redirect('lista_alumnos')

    return render(request, 'core/alumnos.html', {
        'relaciones': relaciones,
        'form': form,
    })


# =========================================================
# DETALLE DEL ALUMNO
# =========================================================

@login_required
def detalle_alumno(request, alumno_id):

    # Solo entrenadores
    if request.user.perfil.rol != 'entrenador':
        return redirect('dashboard')

    # Verificar que el alumno pertenece al entrenador
    relacion = EntrenadorAlumno.objects.filter(
        entrenador=request.user,
        alumno_id=alumno_id
    ).select_related(
        'alumno',
        'alumno__perfil'
    ).first()

    if not relacion:
        return redirect('lista_alumnos')

    alumno = relacion.alumno


    # =====================================================
    # DATOS FÍSICOS ACTUALES
    # =====================================================

    datos_fisicos, creado = DatosFisicos.objects.get_or_create(
        alumno=alumno
    )


    # =====================================================
    # HISTORIAL FÍSICO
    # =====================================================

    historial_fisico = HistorialFisico.objects.filter(
        alumno=alumno
    ).order_by('-fecha')

    datos_grafico = {
    'fechas': [
        registro.fecha.strftime('%d/%m/%Y')
        for registro in historial_fisico
    ],
    'peso': [
        registro.peso_kg
        for registro in historial_fisico
    ],
    'grasa': [
        registro.porcentaje_grasa
        for registro in historial_fisico
    ],
    'cintura': [
        registro.cintura_cm
        for registro in historial_fisico
    ],
    'pecho': [
        registro.pecho_cm
        for registro in historial_fisico
    ],
    'brazo': [
        registro.brazo_cm
        for registro in historial_fisico
    ],
    'muslo': [
        registro.muslo_cm
        for registro in historial_fisico
    ],
}

    # =====================================================
    # FORMULARIO DATOS FÍSICOS
    # =====================================================

    form_fisico = FormularioDatosFisicos(
        instance=datos_fisicos
    )


    # =====================================================
    # FORMULARIO HISTORIAL FÍSICO
    # =====================================================

    form_historial = FormularioHistorialFisico()


    # =====================================================
    # FORMULARIO CREAR RUTINA
    # =====================================================

    form_rutina = FormularioRutina(
        entrenador=request.user,
        alumno=alumno
    )


    # =====================================================
    # POST
    # =====================================================

    if request.method == 'POST':


        # -------------------------------------------------
        # GUARDAR DATOS FÍSICOS ACTUALES
        # -------------------------------------------------

        if 'guardar_datos_fisicos' in request.POST:

            form_fisico = FormularioDatosFisicos(
                request.POST,
                instance=datos_fisicos
            )

            if form_fisico.is_valid():

                form_fisico.save()

                return redirect(
                    'detalle_alumno',
                    alumno_id=alumno.id
                )


        # -------------------------------------------------
        # REGISTRAR NUEVA MEDICIÓN
        # -------------------------------------------------

        elif 'registrar_historial' in request.POST:

            form_historial = FormularioHistorialFisico(
                request.POST
            )

            if form_historial.is_valid():

                registro = form_historial.save(
                    commit=False
                )

                registro.alumno = alumno

                registro.save()


                # Actualizar datos físicos actuales
                datos_fisicos.peso_kg = registro.peso_kg

                datos_fisicos.altura_cm = registro.altura_cm

                datos_fisicos.porcentaje_grasa = (
                    registro.porcentaje_grasa
                )

                datos_fisicos.save()


                return redirect(
                    'detalle_alumno',
                    alumno_id=alumno.id
                )


        # -------------------------------------------------
        # CREAR RUTINA
        # -------------------------------------------------

        elif 'crear_rutina' in request.POST:

            form_rutina = FormularioRutina(
                entrenador=request.user,
                alumno=alumno,
                data=request.POST
            )

            if form_rutina.is_valid():

                rutina = form_rutina.save(
                    commit=False
                )

                rutina.entrenador = request.user

                rutina.alumno = alumno

                rutina.save()


                return redirect(
                    'detalle_alumno',
                    alumno_id=alumno.id
                )


    # =====================================================
    # RUTINAS DEL ALUMNO
    # =====================================================

    rutinas = Rutina.objects.filter(
        entrenador=request.user,
        alumno=alumno
    ).order_by('-fecha_inicio')


    # =====================================================
    # SESIONES DEL ALUMNO
    # =====================================================

    sesiones = WorkoutLog.objects.filter(
        alumno=alumno
    ).prefetch_related(
        'ejercicios_log__ejercicio_rutina__ejercicio'
    ).order_by('-fecha')


    # Últimas 5 sesiones
    ultimas_sesiones = sesiones[:5]


    # =====================================================
    # PROGRESO DE EJERCICIOS
    # =====================================================

    logs = ExerciseLog.objects.filter(
        sesion__alumno=alumno
    ).select_related(
        'ejercicio_rutina__ejercicio',
        'sesion'
    ).order_by('sesion__fecha')


    datos_progreso = {}


    for log in logs:

        nombre = log.ejercicio_rutina.ejercicio.nombre


        if nombre not in datos_progreso:

            datos_progreso[nombre] = {
                'fechas': [],
                'pesos': []
            }


        datos_progreso[nombre]['fechas'].append(
            log.sesion.fecha.strftime('%d/%m/%Y')
        )


        datos_progreso[nombre]['pesos'].append(
            log.peso_kg
        )


    # =====================================================
    # RENDER
    # =====================================================

    return render(
        request,
        'core/detalle_alumno.html',
        {
            'alumno': alumno,

            'relacion': relacion,

            'rutinas': rutinas,

            'sesiones': sesiones,

            'ultimas_sesiones': ultimas_sesiones,

            'datos_progreso': json.dumps(
                datos_progreso
            ),

            'form_rutina': form_rutina,

            'datos_fisicos': datos_fisicos,

            'form_fisico': form_fisico,

            'historial_fisico': historial_fisico,

            'form_historial': form_historial,
            
            'datos_grafico': datos_grafico,
        }
    )


# =========================================================
# ELIMINAR ALUMNO
# =========================================================

@login_required
def eliminar_alumno(request, alumno_id):

    if request.user.perfil.rol != 'entrenador':
        return redirect('dashboard')

    EntrenadorAlumno.objects.filter(
        entrenador=request.user,
        alumno_id=alumno_id
    ).delete()

    return redirect('lista_alumnos')


# =========================================================
# LISTA DE RUTINAS
# =========================================================

@login_required
def lista_rutinas(request):

    if request.user.perfil.rol != 'entrenador':
        return redirect('dashboard')

    rutinas = Rutina.objects.filter(
        entrenador=request.user
    ).select_related(
        'alumno'
    )

    form = FormularioRutina(
        entrenador=request.user
    )


    if request.method == 'POST':

        form = FormularioRutina(
            request.user,
            request.POST
        )

        if form.is_valid():

            rutina = form.save(
                commit=False
            )

            rutina.entrenador = request.user

            rutina.save()

            return redirect(
                'detalle_rutina',
                rutina_id=rutina.id
            )


    return render(
        request,
        'core/rutinas.html',
        {
            'rutinas': rutinas,
            'form': form,
        }
    )


# =========================================================
# DETALLE DE RUTINA
# =========================================================

@login_required
def detalle_rutina(request, rutina_id):

    rutina = get_object_or_404(
        Rutina,
        id=rutina_id,
        entrenador=request.user
    )

    ejercicios = rutina.ejercicios.select_related(
        'ejercicio'
    ).order_by('orden')

    form = FormularioEjercicioDeRutina()

    if request.method == 'POST':

        form = FormularioEjercicioDeRutina(
            request.POST
        )

        if form.is_valid():

            ejercicio_rutina = form.save(commit=False)
            ejercicio_rutina.rutina = rutina

            ultimo_orden = rutina.ejercicios.order_by(
                '-orden'
            ).first()

            if ultimo_orden:
                ejercicio_rutina.orden = ultimo_orden.orden + 1
            else:
                ejercicio_rutina.orden = 1

            ejercicio_rutina.save()

            return redirect(
                'detalle_rutina',
                rutina_id=rutina.id
            )

    return render(
        request,
        'core/detalle_rutina.html',
        {
            'rutina': rutina,
            'ejercicios': ejercicios,
            'form': form,
        }
    )

@login_required
def editar_ejercicio_rutina(request, ejercicio_id):
    if request.user.perfil.rol != 'entrenador':
        return redirect('dashboard')

    ejercicio_rutina = get_object_or_404(
        EjercicioDeRutina,
        id=ejercicio_id,
        rutina__entrenador=request.user
    )

    if request.method == 'POST':
        form = FormularioEjercicioDeRutina(
            request.POST,
            instance=ejercicio_rutina
        )

        if form.is_valid():
            form.save()

            return redirect(
                'detalle_rutina',
                rutina_id=ejercicio_rutina.rutina.id
            )

    else:
        form = FormularioEjercicioDeRutina(
            instance=ejercicio_rutina
        )

    return render(
        request,
        'core/editar_ejercicio_rutina.html',
        {
            'ejercicio_rutina': ejercicio_rutina,
            'form': form,
        }
    )

@login_required
def subir_ejercicio_rutina(request, ejercicio_id):

    if request.user.perfil.rol != 'entrenador':
        return redirect('dashboard')

    ejercicio_actual = get_object_or_404(
        EjercicioDeRutina,
        id=ejercicio_id,
        rutina__entrenador=request.user
    )

    ejercicio_anterior = (
        EjercicioDeRutina.objects
        .filter(
            rutina=ejercicio_actual.rutina,
            orden__lt=ejercicio_actual.orden
        )
        .order_by('-orden')
        .first()
    )

    if ejercicio_anterior:

        orden_actual = ejercicio_actual.orden

        ejercicio_actual.orden = ejercicio_anterior.orden
        ejercicio_anterior.orden = orden_actual

        ejercicio_actual.save()
        ejercicio_anterior.save()

    return redirect(
        'detalle_rutina',
        rutina_id=ejercicio_actual.rutina.id
    )


@login_required
def bajar_ejercicio_rutina(request, ejercicio_id):

    if request.user.perfil.rol != 'entrenador':
        return redirect('dashboard')

    ejercicio_actual = get_object_or_404(
        EjercicioDeRutina,
        id=ejercicio_id,
        rutina__entrenador=request.user
    )

    ejercicio_siguiente = (
        EjercicioDeRutina.objects
        .filter(
            rutina=ejercicio_actual.rutina,
            orden__gt=ejercicio_actual.orden
        )
        .order_by('orden')
        .first()
    )

    if ejercicio_siguiente:

        orden_actual = ejercicio_actual.orden

        ejercicio_actual.orden = ejercicio_siguiente.orden
        ejercicio_siguiente.orden = orden_actual

        ejercicio_actual.save()
        ejercicio_siguiente.save()

    return redirect(
        'detalle_rutina',
        rutina_id=ejercicio_actual.rutina.id
    )
    
    
# =========================================================
# ELIMINAR EJERCICIO DE RUTINA
# =========================================================

@login_required
def eliminar_ejercicio_rutina(
    request,
    ejercicio_id
):

    ejercicio = get_object_or_404(
        EjercicioDeRutina,
        id=ejercicio_id,
        rutina__entrenador=request.user
    )

    rutina_id = ejercicio.rutina.id

    ejercicio.delete()

    return redirect(
        'detalle_rutina',
        rutina_id=rutina_id
    )

@login_required
def editar_rutina(request, rutina_id):
    if request.user.perfil.rol != 'entrenador':
        return redirect('dashboard')

    rutina = get_object_or_404(
        Rutina,
        id=rutina_id,
        entrenador=request.user
    )

    if request.method == 'POST':
        form = FormularioRutina(
            request.user,
            request.POST,
            instance=rutina
        )

        if form.is_valid():
            rutina = form.save(commit=False)
            rutina.entrenador = request.user
            rutina.save()

            return redirect(
                'detalle_rutina',
                rutina_id=rutina.id
            )

    else:
        form = FormularioRutina(
            entrenador=request.user,
            instance=rutina
        )

    return render(request, 'core/editar_rutina.html', {
        'rutina': rutina,
        'form': form,
    })


@login_required
def eliminar_rutina(request, rutina_id):
    if request.user.perfil.rol != 'entrenador':
        return redirect('dashboard')

    rutina = get_object_or_404(
        Rutina,
        id=rutina_id,
        entrenador=request.user
    )

    if request.method == 'POST':
        rutina.delete()
        return redirect('lista_rutinas')

    return redirect(
        'detalle_rutina',
        rutina_id=rutina.id
    )


@login_required
def cambiar_estado_rutina(request, rutina_id):
    if request.user.perfil.rol != 'entrenador':
        return redirect('dashboard')

    rutina = get_object_or_404(
        Rutina,
        id=rutina_id,
        entrenador=request.user
    )

    if request.method == 'POST':
        rutina.activa = not rutina.activa
        rutina.save()

    return redirect(
        'detalle_rutina',
        rutina_id=rutina.id
    )
    
# =========================================================
# MI RUTINA
# =========================================================

@login_required
def mi_rutina(request):

    if request.user.perfil.rol != 'alumno':
        return redirect('dashboard')

    rutina = Rutina.objects.filter(
        alumno=request.user,
        activa=True
    ).first()


    ejercicios = (
        rutina.ejercicios.select_related('ejercicio')
        if rutina
        else []
    )


    return render(
        request,
        'core/mi_rutina.html',
        {
            'rutina': rutina,
            'ejercicios': ejercicios,
        }
    )


# =========================================================
# REGISTRAR SESIÓN
# =========================================================

@login_required
def registrar_sesion(request, rutina_id):

    if request.user.perfil.rol != 'alumno':
        return redirect('dashboard')

    rutina = get_object_or_404(
        Rutina,
        id=rutina_id,
        alumno=request.user
    )

    ejercicios = rutina.ejercicios.select_related(
        'ejercicio'
    )


    if request.method == 'POST':

        form_sesion = FormularioSesion(
            request.POST
        )


        if form_sesion.is_valid():

            sesion = form_sesion.save(
                commit=False
            )

            sesion.alumno = request.user

            sesion.rutina = rutina

            sesion.save()


            for ej in ejercicios:

                peso = request.POST.get(
                    f'peso_{ej.id}'
                )

                reps = request.POST.get(
                    f'reps_{ej.id}'
                )

                series = request.POST.get(
                    f'series_{ej.id}'
                )

                comentario = request.POST.get(
                    f'comentario_{ej.id}',
                    ''
                )


                if peso and reps and series:

                    ExerciseLog.objects.create(

                        sesion=sesion,

                        ejercicio_rutina=ej,

                        peso_kg=float(peso),

                        repeticiones_hechas=int(
                            reps
                        ),

                        series_hechas=int(
                            series
                        ),

                        comentario=comentario
                    )


            return redirect('historial')


    else:

        form_sesion = FormularioSesion()


    return render(
        request,
        'core/registrar_sesion.html',
        {
            'rutina': rutina,
            'ejercicios': ejercicios,
            'form_sesion': form_sesion,
        }
    )


# =========================================================
# HISTORIAL
# =========================================================

@login_required
def historial(request):

    if request.user.perfil.rol != 'alumno':
        return redirect('dashboard')

    sesiones = WorkoutLog.objects.filter(
        alumno=request.user
    ).prefetch_related(
        'ejercicios_log__ejercicio_rutina__ejercicio'
    ).order_by('-fecha')


    return render(
        request,
        'core/historial.html',
        {
            'sesiones': sesiones,
        }
    )


# =========================================================
# PROGRESO
# =========================================================

@login_required
def progreso(request):

    if request.user.perfil.rol != 'alumno':
        return redirect('dashboard')


    logs = ExerciseLog.objects.filter(
        sesion__alumno=request.user
    ).select_related(
        'ejercicio_rutina__ejercicio',
        'sesion'
    ).order_by(
        'sesion__fecha'
    )


    datos_por_ejercicio = {}


    for log in logs:

        nombre = (
            log.ejercicio_rutina
            .ejercicio
            .nombre
        )


        if nombre not in datos_por_ejercicio:

            datos_por_ejercicio[nombre] = {
                'fechas': [],
                'pesos': []
            }


        fecha_str = (
            log.sesion.fecha.strftime(
                '%d/%m/%Y'
            )
        )


        if fecha_str not in datos_por_ejercicio[
            nombre
        ]['fechas']:

            datos_por_ejercicio[
                nombre
            ]['fechas'].append(
                fecha_str
            )

            datos_por_ejercicio[
                nombre
            ]['pesos'].append(
                log.peso_kg
            )


    return render(
        request,
        'core/progreso.html',
        {
            'datos_json': json.dumps(
                datos_por_ejercicio
            ),

            'ejercicios': list(
                datos_por_ejercicio.keys()
            ),
        }
    )