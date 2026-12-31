import { Component, OnDestroy, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { Router, RouterLink, RouterOutlet } from '@angular/router';
import { Subscription } from 'rxjs';


interface AuthResponse {
  message: string;
  username: string;
}

interface SessionResponse {
  authenticated: boolean;
  username?: string;
}

interface Task {
  id: number;
  title: string;
  description: string;
  is_completed: boolean;
  assigned_by_label: string;
  deadline: string | null;
  created_at: string;
}

interface TaskListResponse {
  tasks: Task[];
}

interface CreateTaskResponse {
  task: Task;
}

interface AssistantResponse {
  reply: string;
}

interface ChatMessage {
  role: 'user' | 'assistant';
  text: string;
}

interface TaskNotification {
  id: number;
  message: string;
  is_read: boolean;
  created_at: string;
  task_id: number | null;
}

interface NotificationListResponse {
  notifications: TaskNotification[];
}


@Component({
  selector: 'app-root',
  standalone: true,
  imports: [FormsModule, RouterLink, RouterOutlet],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App implements OnInit, OnDestroy {
  isSignup = false;
  loggedInUser = '';

  username = '';
  email = '';
  password = '';
  confirmPassword = '';

  // Existing assistant fields; separate assistant page uses its own component.
  assistantInput = '';
  assistantLoading = false;
  assistantError = '';
  chatMessages: ChatMessage[] = [];
  private assistantRequest?: Subscription;

  tasks: Task[] = [];
  taskTitle = '';
  taskDescription = '';

  priorityResults: { [taskId: number]: string } = {};

  // Live notification.
  notification = '';
  private socket?: WebSocket;

  // Saved notification history.
  notifications: TaskNotification[] = [];
  showNotifications = false;
  notificationsLoading = false;
  notificationsError = '';
  private notificationListRequest?: Subscription;
  private notificationReadRequests = new Subscription();

  error = '';
  taskError = '';
  csrfReady = false;
  loading = false;
  taskLoading = false;

  constructor(
    private http: HttpClient,
    public router: Router
  ) {}

  ngOnInit(): void {
    this.http.get('/api/csrf/').subscribe({
      next: () => {
        this.csrfReady = true;
        this.checkSession();
      },
      error: () => {
        this.error = 'Django se connection nahi ho paaya.';
      }
    });
  }

  ngOnDestroy(): void {
    this.assistantRequest?.unsubscribe();
    this.notificationListRequest?.unsubscribe();
    this.notificationReadRequests.unsubscribe();
    this.disconnectNotifications();
  }

  checkSession(): void {
    this.http.get<SessionResponse>('/api/session/').subscribe({
      next: (response) => {
        if (response.authenticated && response.username) {
          this.loggedInUser = response.username;
          this.loadTasks();
          this.connectNotifications();
          this.loadNotifications();
        }
      },
      error: () => {
        this.error = 'Session check nahi ho paaya.';
      }
    });
  }

  switchPage(): void {
    this.isSignup = !this.isSignup;
    this.error = '';
    this.password = '';
    this.confirmPassword = '';
  }

  submit(): void {
    this.error = '';
    this.loading = true;

    const url = this.isSignup ? '/api/signup/' : '/api/login/';

    const data = this.isSignup
      ? {
          username: this.username,
          email: this.email,
          password1: this.password,
          password2: this.confirmPassword
        }
      : {
          username: this.username,
          password: this.password
        };

    this.http.post<AuthResponse>(url, data).subscribe({
      next: (response) => {
        this.loading = false;
        this.loggedInUser = response.username;
        this.password = '';
        this.confirmPassword = '';

        this.loadTasks();
        this.connectNotifications();
        this.loadNotifications();
      },
      error: (response) => {
        this.loading = false;
        const formErrors = response.error?.errors;

        if (formErrors) {
          this.error = Object.entries(formErrors)
            .flatMap(([field, errors]) =>
              (errors as { message: string }[]).map(
                (item) => `${field}: ${item.message}`
              )
            )
            .join(' ');
        } else {
          this.error = response.error?.error || 'Request failed. Try again.';
        }
      }
    });
  }

  loadTasks(): void {
    this.taskError = '';

    this.http.get<TaskListResponse>('/api/tasks/').subscribe({
      next: (response) => {
        this.tasks = response.tasks;
      },
      error: () => {
        this.taskError = 'Tasks load nahi ho paaye.';
      }
    });
  }

  addTask(): void {
    this.taskError = '';
    this.taskLoading = true;

    this.http.post<CreateTaskResponse>('/api/tasks/', {
      title: this.taskTitle,
      description: this.taskDescription
    }).subscribe({
      next: (response) => {
        this.tasks = [response.task, ...this.tasks];
        this.taskTitle = '';
        this.taskDescription = '';
        this.taskLoading = false;
      },
      error: () => {
        this.taskError = 'Task add nahi ho paaya. Title check karke try karo.';
        this.taskLoading = false;
      }
    });
  }

  logout(): void {
    this.http.post('/api/logout/', {}).subscribe({
      next: () => {
        this.disconnectNotifications();

        this.assistantRequest?.unsubscribe();
        this.assistantRequest = undefined;
        this.assistantInput = '';
        this.assistantLoading = false;
        this.assistantError = '';
        this.chatMessages = [];

        // Pending notification requests cancel karke history clear karo.
        this.notificationListRequest?.unsubscribe();
        this.notificationListRequest = undefined;
        this.notificationReadRequests.unsubscribe();
        this.notificationReadRequests = new Subscription();

        this.notifications = [];
        this.showNotifications = false;
        this.notificationsLoading = false;
        this.notificationsError = '';

        this.loggedInUser = '';
        this.tasks = [];
        this.priorityResults = {};

        this.username = '';
        this.email = '';
        this.password = '';
        this.confirmPassword = '';

        this.taskTitle = '';
        this.taskDescription = '';
        this.taskError = '';
        this.error = '';
        this.isSignup = false;
      },
      error: () => {
        this.taskError = 'Logout nahi ho paaya. Try again.';
      }
    });
  }

  toggleTask(task: Task): void {
    this.taskError = '';

    this.http.post<CreateTaskResponse>(
      `/api/tasks/${task.id}/toggle/`,
      {}
    ).subscribe({
      next: (response) => {
        this.tasks = this.tasks.map((item) =>
          item.id === task.id ? response.task : item
        );
      },
      error: () => {
        this.taskError = 'Task status update nahi ho paaya.';
      }
    });
  }

  deleteTask(task: Task): void {
    if (!confirm(`Delete "${task.title}"?`)) {
      return;
    }

    this.taskError = '';

    this.http.post(`/api/tasks/${task.id}/delete/`, {}).subscribe({
      next: () => {
        this.tasks = this.tasks.filter((item) => item.id !== task.id);
        delete this.priorityResults[task.id];
      },
      error: () => {
        this.taskError = 'Task delete nahi ho paaya.';
      }
    });
  }

  checkPriority(task: Task): void {
    this.priorityResults[task.id] = 'Checking priority...';

    this.http.get<{ priority: string }>(
      `/api/tasks/${task.id}/priority/`
    ).subscribe({
      next: (response) => {
        this.priorityResults[task.id] = `Priority: ${response.priority}`;
      },
      error: (response) => {
        this.priorityResults[task.id] =
          response.error?.error || 'Could not check priority.';
      }
    });
  }

  sendAssistantMessage(): void {
    const message = this.assistantInput.trim();

    if (!message || this.assistantLoading) {
      return;
    }

    this.assistantError = '';
    this.assistantLoading = true;

    this.chatMessages = [
      ...this.chatMessages,
      { role: 'user', text: message }
    ];

    this.assistantInput = '';

    this.assistantRequest = this.http.post<AssistantResponse>(
      '/api/assistant/chat/',
      { message }
    ).subscribe({
      next: (response) => {
        this.chatMessages = [
          ...this.chatMessages,
          { role: 'assistant', text: response.reply }
        ];
        this.assistantLoading = false;
      },
      error: (response) => {
        this.assistantError =
          response.error?.error || 'Assistant se connection nahi ho paaya.';
        this.assistantLoading = false;
      }
    });
  }

  // Notification history methods.
  get unreadCount(): number {
    return this.notifications.filter((item) => !item.is_read).length;
  }

  loadNotifications(): void {
    // Purani list request ko cancel karo, taaki latest response dikhe.
    this.notificationListRequest?.unsubscribe();

    this.notificationsError = '';
    this.notificationsLoading = true;

    this.notificationListRequest = this.http
      .get<NotificationListResponse>('/api/notifications/')
      .subscribe({
        next: (response) => {
          this.notifications = response.notifications;
          this.notificationsLoading = false;
        },
        error: () => {
          this.notificationsError = 'Notifications load nahi ho paayi.';
          this.notificationsLoading = false;
        }
      });
  }

  toggleNotificationHistory(): void {
    this.showNotifications = !this.showNotifications;

    if (this.showNotifications) {
      this.loadNotifications();
    }
  }

  markNotificationRead(item: TaskNotification): void {
    if (item.is_read) {
      return;
    }

    this.notificationsError = '';

    const request = this.http.post<{ id: number; is_read: boolean }>(
      `/api/notifications/${item.id}/read/`,
      {}
    ).subscribe({
      next: (response) => {
        this.notifications = this.notifications.map((notification) =>
          notification.id === response.id
            ? { ...notification, is_read: response.is_read }
            : notification
        );

        // Server se latest state dobara lo.
        this.loadNotifications();
      },
      error: () => {
        this.notificationsError = 'Notification read mark nahi ho paayi.';
      }
    });

    this.notificationReadRequests.add(request);
  }

  formatNotificationDate(value: string): string {
    return new Date(value).toLocaleString('en-IN', {
      dateStyle: 'medium',
      timeStyle: 'short'
    });
  }

  connectNotifications(): void {
    this.socket?.close();

    const socket = new WebSocket(
      'ws://localhost:8000/ws/tasks/notifications/'
    );

    this.socket = socket;

    socket.onopen = () => {
      console.log('Notification WebSocket connected.');

      // Connection banne ke baad latest history sync karo.
      this.loadNotifications();
    };

    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        this.notification = data.message;
        this.loadNotifications();
      } catch {
        console.error('Invalid notification message.');
      }
    };

    socket.onclose = () => {
      console.log('Notification WebSocket disconnected.');
    };

    socket.onerror = () => {
      console.error('Notification WebSocket error.');
    };
  }

  disconnectNotifications(): void {
    if (this.socket) {
      // Purane socket ke callbacks logout ke baad UI update na karein.
      this.socket.onopen = null;
      this.socket.onmessage = null;
      this.socket.close();
      this.socket = undefined;
    }

    this.notification = '';
  }

  refreshTasks(): void {
    this.loadTasks();
    this.notification = '';
  }
}