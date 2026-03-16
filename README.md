Workout Tracker 🏋️

A simple workout tracking web application built with Django.
Users can log workouts, track exercises, and monitor their training progress.

Features

Create workouts

Add multiple exercises per workout

Track sets, reps, and weight

Edit existing workouts

Delete workouts

View workout history

Exercises linked to muscle groups

Future plans:

AI workout analysis

Progress statistics

Strength tracking

Training insights

Tech Stack

Python

Django

SQLite

HTML / CSS

JavaScript

Project Structure
workout-tracker/
│
├── workouts/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   └── templates/
│
├── templates/
│   └── base.html
│
├── manage.py
├── README.md
└── requirements.txt
Installation

Clone the repository:

git clone https://github.com/YOUR_USERNAME/workout-tracker.git
cd workout-tracker

Create virtual environment:

python -m venv venv

Activate environment:

Windows:

venv\Scripts\activate

Mac/Linux:

source venv/bin/activate

Install dependencies:

pip install django

Run migrations:

python manage.py migrate

Start the server:

python manage.py runserver

Open in browser:

http://127.0.0.1:8000/workouts/
Database Models
MuscleGroup

Represents muscle groups such as:

Chest

Back

Legs

Shoulders

Exercise

Represents exercises and links to one or multiple muscle groups.

Workout

Represents a training session.

WorkoutEntry

Stores individual exercises performed during a workout.

Tracks:

exercise

sets

reps

weight

Future Improvements

Planned features:

Workout analytics

Strength progression charts

Volume tracking per muscle group

AI-based workout feedback

Achievement system

Author

Personal project built to practice:

Django backend development

database modeling

workout data tracking

future AI integration
