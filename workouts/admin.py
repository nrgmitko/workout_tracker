from django.contrib import admin

from workouts.models import MuscleGroup, Exercise

# Register your models here.
admin.site.register(MuscleGroup)
admin.site.register(Exercise)