# Task Manager API

A RESTful API for managing tasks with JWT authentication, built using Django & Django REST Framework.

## Features
- CRUD operations for tasks
- User registration & login
- JWT authentication (access & refresh tokens)
- User roles: Admin and Regular users
- Pagination & filtering of tasks
- Swagger & Redoc API documentation
- Unit tests for endpoints

## Setup

1. Clone the repository:

```bash
git clone <repo_url>
cd task_manager

2. Create and activate a virtual environment:

# Linux/macOS
python -m venv myvenv
source myvenv/bin/activate

# Windows
python -m venv myvenv
myvenv\Scripts\activate



3. Install project dependencies:

pip install -r requirements.txt

4. Apply migrations to set up the database:

python manage.py makemigrations
python manage.py migrate


5. Create a superuser (optional, for admin panel access):

python manage.py createsuperuser

6. Run the development server:

Admin panel: http://127.0.0.1:8000/admin/

Swagger docs: http://127.0.0.1:8000/api/docs/swagger/

Redoc docs: http://127.0.0.1:8000/api/docs/redoc/