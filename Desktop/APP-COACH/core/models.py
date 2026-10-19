from django.db import models
from django.contrib.auth.models import User


class Perfil(models.Model):
    ROL_CHOICES = [
        ('entrenador', 'Entrenador'),
        ('alumno', 'Alumno'),
    ]
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    rol = models.CharField(max_length=20, choices=ROL_CHOICES)
    telefono = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.usuario.username} ({self.rol})"


class Ejercicio(models.Model):
    GRUPOS = [
        ('pecho', 'Pecho'),
        ('espalda', 'Espalda'),
        ('piernas', 'Piernas'),
        ('hombros', 'Hombros'),
        ('brazos', 'Brazos'),
        ('core', 'Core'),
    ]
    nombre = models.CharField(max_length=100)
    grupo_muscular = models.CharField(max_length=50, choices=GRUPOS)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.nombre


class Rutina(models.Model):
    entrenador = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='rutinas_creadas'
    )
    alumno = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='rutinas_asignadas'
    )
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    fecha_inicio = models.DateField()
    activa = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombre} → {self.alumno.username}"


class EjercicioDeRutina(models.Model):
    rutina = models.ForeignKey(
        Rutina, on_delete=models.CASCADE, related_name='ejercicios'
    )
    ejercicio = models.ForeignKey(Ejercicio, on_delete=models.CASCADE)
    series = models.IntegerField()
    repeticiones = models.IntegerField()
    descanso_segundos = models.IntegerField(default=60)
    notas = models.TextField(blank=True)
    orden = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.ejercicio.nombre} - {self.series}x{self.repeticiones}"


class EntrenadorAlumno(models.Model):
    entrenador = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='mis_alumnos'
    )
    alumno = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='mis_entrenadores'
    )
    fecha_inicio = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ('entrenador', 'alumno')

    def __str__(self):
        return f"{self.entrenador.username} → {self.alumno.username}"

class WorkoutLog(models.Model):
    alumno = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='sesiones'
    )
    rutina = models.ForeignKey(
        Rutina, on_delete=models.CASCADE, related_name='sesiones'
    )
    fecha = models.DateField(auto_now_add=True)
    notas = models.TextField(blank=True)

    def __str__(self):
        return f"{self.alumno.username} - {self.fecha}"


class ExerciseLog(models.Model):
    sesion = models.ForeignKey(
        WorkoutLog, on_delete=models.CASCADE, related_name='ejercicios_log'
    )
    ejercicio_rutina = models.ForeignKey(
        EjercicioDeRutina, on_delete=models.CASCADE
    )
    series_hechas = models.IntegerField()
    repeticiones_hechas = models.IntegerField()
    peso_kg = models.FloatField()
    comentario = models.TextField(blank=True)

    def __str__(self):
        return f"{self.ejercicio_rutina.ejercicio.nombre} - {self.peso_kg}kg"
class DatosFisicos(models.Model):
    alumno = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='datos_fisicos'
    )
    peso_kg = models.FloatField(null=True, blank=True)
    altura_cm = models.FloatField(null=True, blank=True)
    porcentaje_grasa = models.FloatField(null=True, blank=True)
    observaciones = models.TextField(blank=True)

    fecha_actualizacion = models.DateField(auto_now=True)

    def __str__(self):
        return f"Datos físicos de {self.alumno.username}"
    
class HistorialFisico(models.Model):
    alumno = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='historial_fisico'
    )

    fecha = models.DateField()

    peso_kg = models.FloatField(null=True, blank=True)
    altura_cm = models.FloatField(null=True, blank=True)
    porcentaje_grasa = models.FloatField(null=True, blank=True)

    cintura_cm = models.FloatField(null=True, blank=True)
    pecho_cm = models.FloatField(null=True, blank=True)
    brazo_cm = models.FloatField(null=True, blank=True)
    muslo_cm = models.FloatField(null=True, blank=True)

    observaciones = models.TextField(blank=True)

    class Meta:
        ordering = ['-fecha']

    def __str__(self):
        return f"{self.alumno.username} - {self.fecha}"