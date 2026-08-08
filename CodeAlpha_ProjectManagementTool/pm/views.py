from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from django.views.decorators.http import require_POST

from .models import Project, Task, TaskComment, Notification
from .forms import RegisterForm, ProjectForm, TaskForm, TaskCommentForm, AddMemberForm


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created! Let's build something.")
            return redirect("project_list")
    else:
        form = RegisterForm()
    return render(request, "pm/register.html", {"form": form})


@login_required
def project_list(request):
    projects = Project.objects.filter(Q(owner=request.user) | Q(members=request.user)).distinct()
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            project.members.add(request.user)
            return redirect("project_detail", pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, "pm/project_list.html", {"projects": projects, "form": form})


def _user_can_access(project, user):
    return project.owner_id == user.id or project.members.filter(id=user.id).exists()


@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not _user_can_access(project, request.user):
        messages.error(request, "You don't have access to that project.")
        return redirect("project_list")

    task_form = TaskForm(project=project)
    member_form = AddMemberForm()

    if request.method == "POST" and "add_task" in request.POST:
        task_form = TaskForm(request.POST, project=project)
        if task_form.is_valid():
            task = task_form.save(commit=False)
            task.project = project
            task.save()
            if task.assigned_to:
                Notification.objects.create(
                    user=task.assigned_to,
                    message=f"You were assigned to task '{task.title}' in {project.name}",
                    link=f"/task/{task.pk}/",
                )
            return redirect("project_detail", pk=pk)

    if request.method == "POST" and "add_member" in request.POST:
        member_form = AddMemberForm(request.POST)
        if member_form.is_valid():
            username = member_form.cleaned_data["username"]
            try:
                new_member = User.objects.get(username=username)
                project.members.add(new_member)
                messages.success(request, f"{username} added to the project.")
            except User.DoesNotExist:
                messages.error(request, f"No user named '{username}' found.")
            return redirect("project_detail", pk=pk)

    tasks_by_status = {
        "todo": project.tasks.filter(status="todo"),
        "in_progress": project.tasks.filter(status="in_progress"),
        "done": project.tasks.filter(status="done"),
    }

    return render(
        request,
        "pm/project_detail.html",
        {
            "project": project,
            "tasks_by_status": tasks_by_status,
            "task_form": task_form,
            "member_form": member_form,
        },
    )


@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)
    project = task.project
    if not _user_can_access(project, request.user):
        messages.error(request, "You don't have access to that task.")
        return redirect("project_list")

    if request.method == "POST":
        form = TaskCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.task = task
            comment.author = request.user
            comment.save()
            notify_users = set(project.members.all())
            if task.assigned_to:
                notify_users.add(task.assigned_to)
            notify_users.discard(request.user)
            for u in notify_users:
                Notification.objects.create(
                    user=u,
                    message=f"{request.user.username} commented on '{task.title}'",
                    link=f"/task/{task.pk}/",
                )
            return redirect("task_detail", pk=pk)
    else:
        form = TaskCommentForm()

    return render(request, "pm/task_detail.html", {"task": task, "project": project, "form": form})


@login_required
@require_POST
def task_update_status(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if not _user_can_access(task.project, request.user):
        messages.error(request, "You don't have access to that task.")
        return redirect("project_list")
    new_status = request.POST.get("status")
    if new_status in dict(Task.STATUS_CHOICES):
        task.status = new_status
        task.save()
    return redirect("project_detail", pk=task.project_id)


@login_required
def notifications(request):
    notes = Notification.objects.filter(user=request.user)
    notes.filter(is_read=False).update(is_read=True)
    return render(request, "pm/notifications.html", {"notifications": notes})
