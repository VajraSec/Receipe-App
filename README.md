# Recipe App

A Django-based recipe manager where users can create, update, and organize recipes with images.

## Features

- User authentication (register, login, logout)
- Recipe CRUD for each logged-in user
- Recipe metadata:
  - Category (Breakfast, Lunch, Dinner, Snack, Dessert, Drink)
  - Cooking time in minutes
  - Public or private visibility
- Explore page for public recipes
- Search, filter, and sorting (recent, most viewed, quickest, most favorited, top rated)
- Favorites system
- Rating and review system (1 to 5 stars + comments)
- View counters and pagination

## Tech Stack

- Python
- Django
- SQLite
- Bootstrap 5

## Project Structure

- core/: Django project settings and root URL configuration
- vege/: Main app for recipe management features
- home/: Home, about, and contact pages
- media/: Uploaded recipe images

## Local Setup (Windows)

1. Clone the repository:

```bash
git clone https://github.com/VajraSec/Receipe-App.git
cd Receipe-App
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install django pillow
```

4. Apply migrations:

```bash
python manage.py migrate
```

5. Run the development server:

```bash
python manage.py runserver
```

6. Open in browser:

- http://127.0.0.1:8000/

## Useful Commands

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py check
```

## Notes

- Uploaded files are stored in the media/ directory.
- SQLite is used for local development.
- In this codebase, the model name and some paths use the word "receipe" as currently implemented.

## Repository

- GitHub: https://github.com/VajraSec/Receipe-App
