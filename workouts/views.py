from collections import defaultdict
from datetime import timedelta

from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, DeleteView

from .forms import WorkoutForm, WorkoutEntryForm
from .models import Workout



# workouts/views.py
from django.views import View
from django.shortcuts import render, redirect
from django.forms import modelformset_factory
from .forms import WorkoutForm, WorkoutEntryForm
from .models import WorkoutEntry, Workout

class LogWorkoutView(View):
    template_name = "workouts/log_workout.html"

    def get(self, request):
        workout_form = WorkoutForm()
        EntryFormSet = modelformset_factory(WorkoutEntry, form=WorkoutEntryForm, extra=0, can_delete=False)
        formset = EntryFormSet(queryset=WorkoutEntry.objects.none())
        return render(request, self.template_name, {
            "workout_form": workout_form,
            "formset": formset,
        })

    def post(self, request):
        workout_form = WorkoutForm(request.POST)
        EntryFormSet = modelformset_factory(WorkoutEntry, form=WorkoutEntryForm, extra=0, can_delete=False)
        formset = EntryFormSet(request.POST)

        if workout_form.is_valid() and formset.is_valid():
            workout = workout_form.save()
            # save each non-empty entry and link it to the workout
            for form in formset:
                if form.cleaned_data:
                    entry = form.save(commit=False)
                    entry.workout = workout
                    entry.save()
            return redirect("workout_success")

        return render(request, self.template_name, {
            "workout_form": workout_form,
            "formset": formset,
        })


class WorkoutListView(ListView):
    model = Workout
    template_name = "workouts/workout_list.html"
    context_object_name = "workouts"
    ordering = ["-date"]  # newest first

class WorkoutDetailView(DetailView):
    model = Workout
    template_name = "workouts/workout_details.html"
    context_object_name = "workout"




class EditWorkoutView(View):
    template_name = "workouts/edit_workout.html"

    def get(self, request, workout_id):
        workout = get_object_or_404(Workout, id=workout_id)
        workout_form = WorkoutForm(instance=workout)
        EntryFormSet = modelformset_factory(WorkoutEntry, form=WorkoutEntryForm, extra=0, can_delete=True)
        formset = EntryFormSet(queryset=WorkoutEntry.objects.filter(workout=workout))
        return render(request, self.template_name, {
            "workout": workout,
            "workout_form": workout_form,
            "formset": formset,
        })

    def post(self, request, workout_id):
        workout = get_object_or_404(Workout, id=workout_id)
        workout_form = WorkoutForm(request.POST, instance=workout)
        EntryFormSet = modelformset_factory(WorkoutEntry, form=WorkoutEntryForm, extra=0, can_delete=True)
        formset = EntryFormSet(request.POST, queryset=WorkoutEntry.objects.filter(workout=workout))

        if workout_form.is_valid() and formset.is_valid():
            workout = workout_form.save()

            # Save or delete exercises
            for form in formset:
                if form.cleaned_data.get('DELETE'):
                    if form.instance.pk:
                        form.instance.delete()
                else:
                    entry = form.save(commit=False)
                    entry.workout = workout
                    entry.save()

            return redirect("workout_success")

        return render(request, self.template_name, {
            "workout": workout,
            "workout_form": workout_form,
            "formset": formset,
        })

class DeleteWorkoutView(DeleteView):
    model = Workout
    template_name = "workouts/delete_workout.html"
    success_url = reverse_lazy("workout_list")


def progress_tracking(request):
    weeks = int(request.GET.get('weeks', 4))
    end_date = timezone.now().date()
    start_date = end_date - timedelta(weeks=weeks)

    # Get workouts in the time period
    workouts = Workout.objects.filter(
        date__range=[start_date, end_date]
    ).prefetch_related('entries__exercise__muscle_groups')

    # Calculate weekly sets by muscle group
    weekly_data = defaultdict(lambda: defaultdict(int))
    all_muscle_groups = set()

    for workout in workouts:
        week_start = workout.date - timedelta(days=workout.date.weekday())
        week_key = week_start.strftime('%Y-%m-%d')

        for entry in workout.entries.all():
            for muscle_group in entry.exercise.muscle_groups.all():
                all_muscle_groups.add(muscle_group.name)
                weekly_data[muscle_group.name][week_key] += entry.sets

    # Process data for template
    weekly_progress = {}
    all_weeks = sorted(set(
        week for muscle_data in weekly_data.values()
        for week in muscle_data.keys()
    ))[-weeks:]

    # If no weeks found, create empty structure
    if not all_weeks:
        all_weeks = [end_date.strftime('%Y-%m-%d')]

    for muscle_group, week_data in weekly_data.items():
        weeks_sets = [week_data.get(week, 0) for week in all_weeks]
        total_sets = sum(weeks_sets)

        weekly_progress[muscle_group] = {
            'weeks': weeks_sets,
            'total_sets': total_sets,
            'percentage': min((total_sets / (max(total_sets, 1) * 10)) * 100, 100) if total_sets > 0 else 0,
            'trend': 'up' if len(weeks_sets) > 1 and weeks_sets[-1] > weeks_sets[0] else 'down' if weeks_sets[-1] <
                                                                                                   weeks_sets[
                                                                                                       0] else 'same'
        }

    # Calculate insights
    if weekly_progress:
        # Most trained muscle group (total sets)
        most_trained = max(weekly_progress.items(), key=lambda x: x[1]['total_sets'])

        # Most Improved - Fixed logic
        improvements = {}
        for muscle, data in weekly_progress.items():
            if len(data['weeks']) >= 2:  # Need at least 2 weeks to calculate improvement
                # Get non-zero weeks to calculate meaningful improvement
                non_zero_weeks = [sets for sets in data['weeks'] if sets > 0]
                if len(non_zero_weeks) >= 2:
                    first_non_zero = non_zero_weeks[0]
                    last_non_zero = non_zero_weeks[-1]

                    if first_non_zero > 0:
                        improvement = ((last_non_zero - first_non_zero) / first_non_zero) * 100
                        improvements[muscle] = improvement

        # FIX: Better handling for most improved
        if improvements:
            # Find the muscle group with highest positive improvement
            positive_improvements = {k: v for k, v in improvements.items() if v > 0}
            if positive_improvements:
                most_improved_muscle = max(positive_improvements.items(), key=lambda x: x[1])
                most_improved_data = {'muscle_group': most_improved_muscle[0],
                                      'increase': round(most_improved_muscle[1])}
            else:
                # If no positive improvements, find the one with least negative change
                least_negative = max(improvements.items(), key=lambda x: x[1])
                most_improved_data = {'muscle_group': least_negative[0], 'increase': round(least_negative[1])}
        else:
            # If no improvements can be calculated, use most trained
            most_improved_data = {'muscle_group': most_trained[0], 'increase': 0}

        # Most Consistent - Fixed logic
        consistencies = {}
        for muscle, data in weekly_progress.items():
            if len(data['weeks']) >= 2:  # Need at least 2 weeks to calculate consistency
                non_zero_weeks = [sets for sets in data['weeks'] if sets > 0]
                if len(non_zero_weeks) >= 2:
                    # Calculate coefficient of variation (lower = more consistent)
                    avg_sets = sum(non_zero_weeks) / len(non_zero_weeks)
                    if avg_sets > 0:
                        std_dev = (sum((x - avg_sets) ** 2 for x in non_zero_weeks) / len(non_zero_weeks)) ** 0.5
                        cv = (std_dev / avg_sets) * 100  # Coefficient of variation
                        consistency_score = max(100 - cv, 0)  # Higher score = more consistent
                        consistencies[muscle] = consistency_score

        # FIX: Better handling for most consistent
        if consistencies:
            most_consistent_muscle = max(consistencies.items(), key=lambda x: x[1])
            consistency_data = {'muscle_group': most_consistent_muscle[0], 'score': round(most_consistent_muscle[1])}
        else:
            # Alternative: Find muscle group with least variation in non-zero weeks
            variations = {}
            for muscle, data in weekly_progress.items():
                non_zero_weeks = [sets for sets in data['weeks'] if sets > 0]
                if len(non_zero_weeks) >= 2:
                    variation = max(non_zero_weeks) - min(non_zero_weeks)
                    variations[muscle] = variation

            if variations:
                most_consistent_muscle = min(variations.items(), key=lambda x: x[1])  # Least variation
                consistency_data = {'muscle_group': most_consistent_muscle[0], 'score': 100 - round(
                    (most_consistent_muscle[1] / max(most_consistent_muscle[1], 1)) * 50)}
            else:
                consistency_data = {'muscle_group': most_trained[0], 'score': 0}

        insights = {
            'most_improved': most_improved_data,
            'most_trained': {'muscle_group': most_trained[0], 'sets': most_trained[1]['total_sets']},
            'consistency': consistency_data,
        }
    else:
        insights = {
            'most_improved': {'muscle_group': 'None', 'increase': 0},
            'most_trained': {'muscle_group': 'None', 'sets': 0},
            'consistency': {'muscle_group': 'None', 'score': 0},
        }

    context = {
        'weekly_progress': dict(weekly_progress),
        'week_labels': [f'W{i + 1}' for i in range(len(all_weeks))],
        'most_improved': insights['most_improved'],
        'most_trained': insights['most_trained'],
        'consistency': insights['consistency'],
        'weeks': weeks,
    }

    return render(request, 'workouts/workout_progress.html', context)