from django.contrib import admin
from .models import Perfil, Ejercicio, Rutina, EjercicioDeRutina, EntrenadorAlumno, WorkoutLog, ExerciseLog

admin.site.register(Perfil)
admin.site.register(Ejercicio)
admin.site.register(Rutina)
admin.site.register(EjercicioDeRutina)
admin.site.register(EntrenadorAlumno)
admin.site.register(WorkoutLog)
admin.site.register(ExerciseLog)