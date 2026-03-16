from django.db import models
from django.utils.text import slugify


# 🔁 Reusable exercise/training type choices
TRAINING_TYPES = [
    ('strength', 'Strength'),
    ('hypertrophy', 'Hypertrophy'),
    ('endurance', 'Endurance'),
]


class MuscleGroup(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["name"]


class Exercise(models.Model):
    name = models.CharField(max_length=100, unique=True)
    muscle_groups = models.ManyToManyField(MuscleGroup, related_name="exercises")
    exercise_type = models.CharField(
        max_length=20,
        choices=TRAINING_TYPES,
        blank=True,
        null=True
    )

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["name"]


class Workout(models.Model):
    date = models.DateField(auto_now_add=True)
    training_type = models.CharField(max_length=20, choices=TRAINING_TYPES)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.training_type.capitalize()} - {self.date}"

    class Meta:
        ordering = ["-date"]


class WorkoutEntry(models.Model):
    workout = models.ForeignKey(Workout, on_delete=models.CASCADE, related_name="entries")
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    sets = models.IntegerField(default=3)
    reps = models.IntegerField(default=10)
    weight = models.FloatField(blank=True, null=True)

    def __str__(self):
        return f"{self.exercise.name} ({self.sets}x{self.reps})"
