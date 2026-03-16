from django.urls import path
from .views import LogWorkoutView, WorkoutListView, WorkoutDetailView, EditWorkoutView, DeleteWorkoutView, \
    progress_tracking
from django.shortcuts import render

urlpatterns = [
    path("log/", LogWorkoutView.as_view(), name="log_workout"),
    path("success/", lambda request: render(request, "workouts/success.html"), name="workout_success"),
    path("", WorkoutListView.as_view(), name="workout_list"),
    path("edit/<int:workout_id>/", EditWorkoutView.as_view(), name="edit_workout"),
    path("<int:pk>/", WorkoutDetailView.as_view(), name="workout_detail"),
    path("delete/<int:pk>/", DeleteWorkoutView.as_view(), name="delete_workout"),
    path('progress/', progress_tracking, name='progress_tracking')

]
