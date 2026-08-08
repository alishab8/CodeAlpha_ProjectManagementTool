# CodeAlpha_ProjectManagementTool

A collaborative project management tool (Trello/Asana-style) built with **Django**, created for the CodeAlpha Full Stack Development internship — **Task 3**.

## Features
- User registration & login (Django auth)
- Create group projects and invite members by username
- Kanban-style task board with 3 columns: **To Do / In Progress / Done**
- Assign tasks to specific project members
- Change task status directly from the board (dropdown, no page reload needed for logic)
- Comment on tasks for team communication
- **In-app notifications** — get notified when you're assigned a task or someone comments on one you're involved in (bonus feature from the task list)
- Django admin panel for managing projects, tasks, and comments

## Tech Stack
- Python 3 / Django 6
- SQLite (default, swappable to Postgres/MySQL)
- Django templates + vanilla CSS

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` to register/login and start creating projects.
Admin panel: `http://127.0.0.1:8000/admin/`

## Project Structure
```
pm_project/   # Django project settings & root urls
pm/            # Main app: models, views, forms, templates
static/css/    # Stylesheet
```

## Data Model
- `Project` — owner, members (many-to-many), name, description
- `Task` — project, title, description, status, assigned_to, due_date
- `TaskComment` — task, author, content
- `Notification` — user, message, link, is_read

## Notes
- Only project owners and members can view/edit a project's board and tasks.
- Notifications are created automatically when a task is assigned or commented on.
- The real-time-updates bonus (WebSockets) was scoped out in favor of a reliable, tested in-app notification system — this can be extended with Django Channels if you want true real-time push updates.
