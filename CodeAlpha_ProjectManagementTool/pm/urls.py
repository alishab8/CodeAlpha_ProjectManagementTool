from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.project_list, name="project_list"),
    path("project/<int:pk>/", views.project_detail, name="project_detail"),
    path("task/<int:pk>/", views.task_detail, name="task_detail"),
    path("task/<int:pk>/status/", views.task_update_status, name="task_update_status"),
    path("notifications/", views.notifications, name="notifications"),

    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="pm/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="login"), name="logout"),
]
