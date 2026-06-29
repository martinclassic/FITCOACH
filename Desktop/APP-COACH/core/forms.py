from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Perfil, EntrenadorAlumno, Rutina, EjercicioDeRutina, Ejercicio, WorkoutLog, ExerciseLog

class FormularioRegistro(UserCreationForm):
    email = forms.EmailField(required=True)
    rol = forms.ChoiceField(choices=[
        ('entrenador', 'Soy Entrenador'),
        ('alumno', 'Soy Alumno'),
    ])

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'rol']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            Perfil.objects.create(
                usuario=user,
                rol=self.cleaned_data['rol']
            )
        return user

class FormularioAgregarAlumno(forms.Form):
    username = forms.CharField(
        label='Username del alumno',
        max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'Escribe el username del alumno'})
    )

    def clean_username(self):
        username = self.cleaned_data['username']
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise forms.ValidationError('No existe un usuario con ese username.')
        if not hasattr(user, 'perfil') or user.perfil.rol != 'alumno':
            raise forms.ValidationError('Ese usuario no tiene rol de alumno.')
        return username


class FormularioRutina(forms.ModelForm):
    class Meta:
        model = Rutina
        fields = ['nombre', 'descripcion', 'alumno', 'fecha_inicio']
        widgets = {
            'fecha_inicio': forms.DateInput(attrs={'type': 'date'}),
            'descripcion': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, entrenador, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo muestra los alumnos de este entrenador
        alumnos_ids = EntrenadorAlumno.objects.filter(
            entrenador=entrenador
        ).values_list('alumno_id', flat=True)
        self.fields['alumno'].queryset = User.objects.filter(id__in=alumnos_ids)
        self.fields['alumno'].label = 'Asignar a alumno'


class FormularioEjercicioDeRutina(forms.ModelForm):
    class Meta:
        model = EjercicioDeRutina
        fields = ['ejercicio', 'series', 'repeticiones', 'descanso_segundos', 'notas']
        widgets = {
            'notas': forms.Textarea(attrs={'rows': 2}),
        }
class FormularioSesion(forms.ModelForm):
    class Meta:
        model = WorkoutLog
        fields = ['notas']
        widgets = {
            'notas': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Comentarios generales de la sesión...'}),
        }


class FormularioExerciseLog(forms.ModelForm):
    class Meta:
        model = ExerciseLog
        fields = ['series_hechas', 'repeticiones_hechas', 'peso_kg', 'comentario']
        widgets = {
            'comentario': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Opcional...'}),
        }