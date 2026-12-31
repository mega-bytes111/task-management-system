import json

from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.http import require_GET, require_POST
from .forms import SignupForm
from .forms import TaskForm
from .models import Task,Notification
from django.contrib.auth import logout
from django.shortcuts import get_object_or_404


@require_GET
def csrf_token(request):
    # Browser ko CSRF cookie set karne ke liye.
    return JsonResponse({'csrfToken': get_token(request)})


@require_POST
def api_login(request):
    try:
        data = json.loads(request.body)

        if not isinstance(data, dict):
            raise ValueError('Expected a JSON object')

    except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
        return JsonResponse(
            {'error': 'Invalid request data.'},
            status=400,
        )

    form = AuthenticationForm(request, data=data)

    if not form.is_valid():
        return JsonResponse(
            {'error': 'Invalid username or password.'},
            status=400,
        )

    user = form.get_user()
    login(request, user)

    return JsonResponse({
        'message': 'Login successful.',
        'username': user.get_username(),
    })

@require_POST
def api_signup(request):
    try:
        data = json.loads(request.body)

        if not isinstance(data, dict):
            raise ValueError('Expected a JSON object')

    except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
        return JsonResponse(
            {'error': 'Invalid request data.'},
            status=400,
        )

    form = SignupForm(data)

    if not form.is_valid():
        return JsonResponse(
            {'errors': form.errors.get_json_data()},
            status=400,
        )

    user = form.save()
    login(request, user)

    return JsonResponse({
        'message': 'Account created successfully.',
        'username': user.get_username(),
    }, status=201)

@require_GET
def api_session(request):
    if not request.user.is_authenticated:
        return JsonResponse({'authenticated': False})

    return JsonResponse({
        'authenticated': True,
        'username': request.user.get_username(),
    })


def task_data(task):
    return {
        'id': task.id,
        'title': task.title,
        'description': task.description,
        'is_completed': task.is_completed,
        'assigned_by_label': task.assigned_by_label,
        'deadline': task.deadline.isoformat() if task.deadline else None,
        'created_at': task.created_at.isoformat(),
    }


def api_tasks(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Login required.'}, status=401)

    if request.method == 'GET':
        tasks = Task.objects.filter(user=request.user).order_by('-created_at')

        return JsonResponse({
            'tasks': [task_data(task) for task in tasks]
        })

    if request.method == 'POST':
        try:
            data = json.loads(request.body)

            if not isinstance(data, dict):
                raise ValueError('Expected a JSON object')

        except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
            return JsonResponse({'error': 'Invalid request data.'}, status=400)

        form = TaskForm(data)

        if not form.is_valid():
            return JsonResponse(
                {'errors': form.errors.get_json_data()},
                status=400,
            )

        task = form.save(commit=False)
        task.user = request.user
        task.assigned_by_label = 'Self'
        task.save()

        return JsonResponse({'task': task_data(task)}, status=201)

    return JsonResponse({'error': 'Method not allowed.'}, status=405)

@require_POST
def api_logout(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Login required.'}, status=401)

    logout(request)
    return JsonResponse({'message': 'Logged out successfully.'})


@require_POST
def api_toggle_task(request, task_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Login required.'}, status=401)

    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.is_completed = not task.is_completed
    task.save()

    return JsonResponse({'task': task_data(task)})


@require_POST
def api_delete_task(request, task_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Login required.'}, status=401)

    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.delete()

    return JsonResponse({'message': 'Task deleted successfully.'})

@require_GET
def api_notifications(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Login required."}, status=401)

    notifications = Notification.objects.filter(
        user=request.user
    ).order_by("-created_at", "-id")

    return JsonResponse({
        "notifications": [
            {
                "id": notification.id,
                "message": notification.message,
                "is_read": notification.is_read,
                "created_at": notification.created_at.isoformat(),
                "task_id": notification.task_id,
            }
            for notification in notifications
        ]
    })


@require_POST
def api_mark_notification_read(request, notification_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Login required."}, status=401)

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        user=request.user,
    )

    if not notification.is_read:
        notification.is_read = True
        notification.save(update_fields=["is_read"])

    return JsonResponse({
        "id": notification.id,
        "is_read": notification.is_read,
    })