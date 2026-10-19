from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

from .models import (
    Perfil,
    EntrenadorAlumno,
    Rutina,
    EjercicioDeRutina,
    Ejercicio,
    WorkoutLog,
    ExerciseLog,
    DatosFisicos,
    HistorialFisico,
)


class FormularioRegistro(UserCreationForm):
    email = forms.EmailField(required=True)

    rol = forms.ChoiceField(
        choices=[
            ('entrenador', 'Soy Entrenador'),
            ('alumno', 'Soy Alumno'),
        ]
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password1',
            'password2',
            'rol'
        ]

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
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Escribe el username del alumno'
            }
        )
    )

    def clean_username(self):
        username = self.cleaned_data['username']

        try:
            user = User.objects.get(username=username)

        except User.DoesNotExist:
            raise forms.ValidationError(
                'No existe un usuario con ese username.'
            )

        if not hasattr(user, 'perfil') or user.perfil.rol != 'alumno':
            raise forms.ValidationError(
                'Ese usuario no tiene rol de alumno.'
            )

        return username


class FormularioRutina(forms.ModelForm):

    class Meta:
        model = Rutina

        fields = [
            'nombre',
            'descripcion',
            'alumno',
            'fecha_inicio'
        ]

        widgets = {
            'fecha_inicio': forms.DateInput(
                attrs={
                    'type': 'date'
                }
            ),

            'descripcion': forms.Textarea(
                attrs={
                    'rows': 3
                }
            ),
        }

    def __init__(self, entrenador, alumno=None, *args, **kwargs):
        super().__init__(*args, **kwargs)

        alumnos_ids = EntrenadorAlumno.objects.filter(
            entrenador=entrenador
        ).values_list(
            'alumno_id',
            flat=True
        )

        self.fields['alumno'].queryset = User.objects.filter(
            id__in=alumnos_ids
        )

        self.fields['alumno'].label = 'Asignar a alumno'

        if alumno:
            self.fields['alumno'].initial = alumno


class FormularioEjercicioDeRutina(forms.ModelForm):

    class Meta:
        model = EjercicioDeRutina

        fields = [
            'ejercicio',
            'series',
            'repeticiones',
            'descanso_segundos',
            'notas'
        ]

        widgets = {
            'notas': forms.Textarea(
                attrs={
                    'rows': 2
                }
            ),
        }


class FormularioSesion(forms.ModelForm):

    class Meta:
        model = WorkoutLog

        fields = [
            'notas'
        ]

        widgets = {
            'notas': forms.Textarea(
                attrs={
                    'rows': 2,
                    'placeholder': 'Comentarios generales de la sesión...'
                }
            ),
        }


class FormularioExerciseLog(forms.ModelForm):

    class Meta:
        model = ExerciseLog

        fields = [
            'series_hechas',
            'repeticiones_hechas',
            'peso_kg',
            'comentario'
        ]

        widgets = {
            'comentario': forms.Textarea(
                attrs={
                    'rows': 2,
                    'placeholder': 'Opcional...'
                }
            ),
        }



class FormularioDatosFisicos(forms.ModelForm):

    class Meta:
        model = DatosFisicos

        fields = [
            'peso_kg',
            'altura_cm',
            'porcentaje_grasa',
            'observaciones'
        ]

        widgets = {
            'peso_kg': forms.NumberInput(
                attrs={
                    'step': '0.1',
                    'placeholder': 'Ej: 77.5'
                }
            ),

            'altura_cm': forms.NumberInput(
                attrs={
                    'step': '0.1',
                    'placeholder': 'Ej: 170',
                    'min': '50',
                    'max': '250'
                }
            ),

            'porcentaje_grasa': forms.NumberInput(
                attrs={
                    'step': '0.1',
                    'placeholder': 'Ej: 14.3'
                }
            ),

            'observaciones': forms.Textarea(
                attrs={
                    'rows': 3,
                    'placeholder': 'Observaciones sobre el alumno...'
                }
            ),
        }

    def clean_altura_cm(self):
        altura = self.cleaned_data.get('altura_cm')

        if altura is not None:
            if altura < 50 or altura > 250:
                raise forms.ValidationError(
                    'Ingresa la altura en centímetros. '
                    'Ejemplo: 170 para una persona de 1,70 m.'
                )

        return altura

class FormularioHistorialFisico(forms.ModelForm):

    class Meta:
        model = HistorialFisico

        fields = [
            'fecha',
            'peso_kg',
            'altura_cm',
            'porcentaje_grasa',
            'cintura_cm',
            'pecho_cm',
            'brazo_cm',
            'muslo_cm',
            'observaciones',
        ]

        widgets = {
            'fecha': forms.DateInput(
                attrs={
                    'type': 'date'
                }
            ),

            'peso_kg': forms.NumberInput(
                attrs={
                    'step': '0.1',
                    'placeholder': 'Ej: 77.5'
                }
            ),

            'altura_cm': forms.NumberInput(
                attrs={
                    'step': '0.1',
                    'placeholder': 'Ej: 170'
                }
            ),

            'porcentaje_grasa': forms.NumberInput(
                attrs={
                    'step': '0.1',
                    'placeholder': 'Ej: 14.3'
                }
            ),

            'cintura_cm': forms.NumberInput(
                attrs={
                    'step': '0.1',
                    'placeholder': 'Ej: 80'
                }
            ),

            'pecho_cm': forms.NumberInput(
                attrs={
                    'step': '0.1',
                    'placeholder': 'Ej: 100'
                }
            ),

            'brazo_cm': forms.NumberInput(
                attrs={
                    'step': '0.1',
                    'placeholder': 'Ej: 40'
                }
            ),

            'muslo_cm': forms.NumberInput(
                attrs={
                    'step': '0.1',
                    'placeholder': 'Ej: 60'
                }
            ),

            'observaciones': forms.Textarea(
                attrs={
                    'rows': 3,
                    'placeholder': 'Observaciones del progreso...'
                }
            ),
        }