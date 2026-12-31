import asyncio

import aiohttp
from asgiref.sync import sync_to_async
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from .forms import SignupForm, TaskForm
from .models import Task


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('task_list')

    if request.method == 'POST':
        form = SignupForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('task_list')
    else:
        form = SignupForm()

    return render(request, 'tasks/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('task_list')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('task_list')
    else:
        form = AuthenticationForm()

    return render(request, 'tasks/login.html', {'form': form})


@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def task_list(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)

        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.assigned_by_label = 'Self'
            task.save()
            return redirect('task_list')
    else:
        form = TaskForm()

    tasks = Task.objects.filter(user=request.user).order_by('-created_at')

    return render(
        request,
        'tasks/task_list.html',
        {
            'form': form,
            'tasks': tasks,
        }
    )


@login_required
@require_POST
def toggle_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.is_completed = not task.is_completed
    task.save()

    return redirect('task_list')


@login_required
@require_POST
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.delete()

    return redirect('task_list')


@require_GET
async def task_priority(request, task_id):
    # Async view mein user ko asynchronously load karo.
    user = await request.auser()

    if not user.is_authenticated:
        return JsonResponse({'error': 'Login required.'}, status=401)

    # Database lookup sync function ko async context mein safely chalana.
    task = await sync_to_async(get_object_or_404)(
        Task,
        id=task_id,
        user_id=user.pk,
    )

    deadline = task.deadline.isoformat() if task.deadline else None

    try:
        timeout = aiohttp.ClientTimeout(total=3)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(
                'http://127.0.0.1:8081/check-priority/',
                json={'deadline': deadline},
            ) as response:
                response.raise_for_status()
                data = await response.json()

        return JsonResponse({'priority': data['priority']})

    except (aiohttp.ClientError, asyncio.TimeoutError, KeyError, ValueError):
        return JsonResponse(
            {'error': 'Priority service is currently unavailable.'},
            status=503,
        )


def about_page(request):
    return HttpResponse("Hello!, this is my task Manager project.")


def hello_page(request):
    return HttpResponse("Hello, I am learning Django!")