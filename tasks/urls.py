from django.urls import path

from . import api, assistant_api, views


urlpatterns = [
    # Notification APIs
    path(
        "api/notifications/",
        api.api_notifications,
        name="api_notifications",
    ),
    path(
        "api/notifications/<int:notification_id>/read/",
        api.api_mark_notification_read,
        name="api_mark_notification_read",
    ),

    # Assistant APIs
    path(
        "api/assistant/chat/",
        assistant_api.assistant_chat,
        name="assistant_chat",
    ),
    path(
        "api/assistant/history/",
        assistant_api.assistant_history,
        name="assistant_history",
    ),

    # Authentication and task APIs
    path("api/logout/", api.api_logout, name="api_logout"),
    path("api/session/", api.api_session, name="api_session"),
    path("api/tasks/", api.api_tasks, name="api_tasks"),
    path("api/signup/", api.api_signup, name="api_signup"),
    path("api/csrf/", api.csrf_token, name="api_csrf"),
    path("api/login/", api.api_login, name="api_login"),

    path(
        "api/tasks/<int:task_id>/toggle/",
        api.api_toggle_task,
        name="api_toggle_task",
    ),
    path(
        "api/tasks/<int:task_id>/delete/",
        api.api_delete_task,
        name="api_delete_task",
    ),
    path(
        "api/tasks/<int:task_id>/priority/",
        views.task_priority,
        name="api_task_priority",
    ),

    # Existing Django template routes
    path("hello/", views.hello_page, name="hello"),
    path("about/", views.about_page, name="about"),
    path("", views.task_list, name="task_list"),
    path("signup/", views.signup_view, name="signup"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path(
        "task/<int:task_id>/toggle/",
        views.toggle_task,
        name="toggle_task",
    ),
    path(
        "task/<int:task_id>/delete/",
        views.delete_task,
        name="delete_task",
    ),
    path(
        "task/<int:task_id>/priority/",
        views.task_priority,
        name="task_priority",
    ),
]