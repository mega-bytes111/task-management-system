# Task Management System

A task management application built with **Angular** and **Django**. Users can register, log in, create and manage their own tasks, and view tasks assigned by an administrator.

The application includes an **AI Task Assistant** built with **LangChain, LangGraph, and Groq**. The assistant can answer questions about the logged-in user's tasks and provide a **Neo4j user–task graph summary** using read-only tools. Chat history is saved per user and can be viewed after logging out and back in.

**SQLite remains the primary database.** Neo4j stores a separate user–task relationship graph synchronized by a background worker.

The Angular frontend communicates with Django through JSON APIs. Administrators manage tasks and users through Django's built-in admin panel. The project also demonstrates persistent notifications, WebSockets, asynchronous HTTP communication using aiohttp, request validation using Pydantic, and automated testing with pytest.

## Features

### User Features

- Register using a username, email address, and password.
- Log in and log out using Django session authentication.
- Create tasks with a title and an optional description.
- View tasks associated with the logged-in user.
- Mark tasks as completed or pending.
- Delete their own tasks.
- View the assignment label and deadline for each task.
- Receive live notifications when an admin assigns a task.
- View saved notifications, including assignments received while offline.
- Mark notifications as read and view the unread count.
- Check task priority based on its deadline.

### AI Task Assistant

- Use the assistant on a separate Angular page.
- Ask questions about tasks in natural language.
- View information about pending tasks, completed tasks, and deadlines.
- Use a LangChain tool to retrieve up to 50 recent tasks belonging to the logged-in user.
- Request a Neo4j user–task graph summary.
- Verify graph-linked task ownership and status against SQLite before returning summary counts.
- Generate responses with a Groq-hosted chat model.
- Route responses through a custom LangGraph workflow.
- Save successful user messages and assistant replies in the database.
- View the latest 100 saved messages after returning to the assistant page or logging in again.
- Keep each user's chat history separate.

The assistant is currently **read-only**. It cannot create, update, or delete tasks.

Saved chat history is displayed in the UI, but it is **not passed to the model as conversation context**. The assistant therefore does not currently remember previous messages when generating a new reply.

Example questions:

```text
Mere pending tasks dikhao.
Mere tasks ki deadlines kya hain?
Mere completed tasks kaunse hain?
Mere Neo4j graph ki summary dikhao.
Mere task graph mein pending aur completed tasks kitne hain?
```

### Neo4j User–Task Graph

- Store Django user IDs and task data as Neo4j nodes.
- Connect users to their tasks using `HAS_TASK` relationships.
- Rebuild the graph from SQLite using a Django management command.
- Queue task changes in SQLite and process them with a separate worker.
- Synchronize normal task creation, updates, deletion, and reassignment.
- Retry a pending event when a Neo4j write fails.
- Inspect the graph using Cypher in Neo4j Aura.

### Admin Features

- Manage tasks and users using Django's built-in admin panel.
- Assign tasks to users.
- Set, update, or clear a task deadline.
- Record the admin account that assigns a task.
- Set an assignment display label such as **Admin**, **Class Teacher**, or **Manager**.
- Search tasks by title or username.
- Filter tasks by completion status and deadline.

> **Note:** Assignment labels are configurable text. They do not represent verified roles or a role-based permission system.

## Technology Stack

- **Frontend:** Angular 20, TypeScript, HTML, and CSS
- **Backend:** Python and Django
- **Primary database:** SQLite
- **Graph database:** Neo4j Aura and Cypher
- **Neo4j integration:** Official Neo4j Python driver
- **AI model provider:** Groq
- **AI framework:** LangChain
- **AI workflow:** LangGraph
- **Authentication:** Django's built-in authentication and sessions
- **Real-time communication:** WebSockets with Django Channels and Daphne
- **Async HTTP:** aiohttp client and a separate aiohttp service
- **Async programming:** Python `async`/`await` and `asyncio`
- **Data validation:** Django forms and Pydantic v2
- **Environment configuration:** python-dotenv
- **TLS trust store:** truststore
- **Testing:** pytest and pytest-asyncio
- **Logging:** Python's built-in `logging` module

## Project Structure

```text
django_task_project/
├── .env                         # Local secrets; do not commit
├── .gitignore
├── manage.py
├── priority_service.py
├── pytest.ini
├── test_priority_service.py
├── task_manager/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── tasks/
│   ├── management/
│   │   ├── __init__.py
│   │   └── commands/
│   │       ├── __init__.py
│   │       ├── run_graph_sync.py
│   │       └── sync_user_graph.py
│   ├── migrations/
│   ├── templates/
│   │   └── tasks/
│   │       ├── login.html
│   │       ├── signup.html
│   │       └── task_list.html
│   ├── __init__.py
│   ├── admin.py
│   ├── api.py
│   ├── apps.py
│   ├── assistant_api.py
│   ├── consumers.py
│   ├── forms.py
│   ├── models.py
│   ├── routing.py
│   ├── signals.py
│   ├── urls.py
│   └── views.py
├── task-frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── app.config.ts
│   │   │   ├── app.css
│   │   │   ├── app.html
│   │   │   ├── app.ts
│   │   │   └── assistant.ts
│   │   └── styles.css
│   ├── package.json
│   └── proxy.conf.json
└── README.md
```

The original Django templates and routes remain in the project. The Angular application provides the user-facing interface; Django continues to provide the admin panel and backend functionality.

## Requirements

### Application

- Python and pip
- Django
- Django Channels
- Daphne
- aiohttp
- Pydantic v2
- LangChain
- LangGraph
- `langchain-groq`
- `python-dotenv`
- `neo4j` Python driver
- `truststore`
- A Groq account, API key, and access to a supported chat model
- A Neo4j Aura instance and its connection credentials
- Node.js and npm compatible with Angular 20
- Node.js `v22.14.0` and npm `10.9.2` were used during development

### Testing

- pytest
- pytest-asyncio

A Python virtual environment is recommended.

> Use Python and Node.js versions compatible with your installed package versions. For reproducible installations, consider recording tested Python package versions in a `requirements.txt` file.

## Setup and Installation

### 1. Open the project folder

Open a terminal in the project root—the folder containing `manage.py`.

```powershell
cd E:\django_task_project
```

Use the actual project path on your machine.

### 2. Create a virtual environment

Skip this step if you already have one.

```powershell
python -m venv venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
source venv/bin/activate
```

### 4. Install application dependencies

```powershell
python -m pip install django channels daphne aiohttp "pydantic>=2,<3" langchain langchain-groq langgraph python-dotenv neo4j truststore
```

The priority service uses the `Asia/Kolkata` time zone through Python's `zoneinfo`. If your system does not provide time-zone data, install it with:

```powershell
python -m pip install tzdata
```

> If your `settings.py` includes `corsheaders` from an earlier CORS setup, install `django-cors-headers` as well. The local Angular proxy described below does not itself require CORS.

### 5. Install testing dependencies

Install these if you want to run the automated tests:

```powershell
python -m pip install pytest pytest-asyncio
```

### 6. Configure the Django secret key

Ensure `SECRET_KEY` in `task_manager/settings.py` contains a valid secret value. Do not commit real secret keys or share them publicly.

### 7. Configure Groq and Neo4j

Create an API key in [Groq Console](https://console.groq.com/), and create a database instance in [Neo4j Aura](https://console.neo4j.io/).

Create a file named `.env` in the project root, next to `manage.py`:

```dotenv
GROQ_API_KEY=your-groq-api-key
GROQ_MODEL=openai/gpt-oss-20b

NEO4J_URI=your-neo4j-connection-uri
NEO4J_USERNAME=your-neo4j-username
NEO4J_PASSWORD=your-neo4j-password
NEO4J_DATABASE=neo4j
```

Replace the placeholders with your own credentials. Use the database name provided by your Neo4j instance.

Django loads `.env` through `python-dotenv` when it starts. The Neo4j management commands also use these settings.

`openai/gpt-oss-20b` was used during development. Model availability can change by account and over time; select a currently available model that supports tool calling. If `GROQ_MODEL` is not set, the code defaults to `openai/gpt-oss-20b`.

> **Keep credentials secret.** Do not commit `.env`, put secrets in Angular code, or share them publicly. Make sure `.env` is included in `.gitignore`.

#### TLS trust configuration

The current Django settings use `truststore.inject_into_ssl()` so Python can use the system trust store. This resolved a certificate verification issue in the Windows development environment. Certificate verification remains enabled.

This configuration affects TLS connections throughout the Django process, not just Neo4j. If a connection fails, check the system clock, network, and trusted certificate configuration rather than disabling TLS verification.

### 8. Apply database migrations

```powershell
python manage.py migrate
```

This creates the database tables for tasks, notifications, chat messages, graph sync events, and other Django models.

### 9. Create an admin account

```powershell
python manage.py createsuperuser
```

Follow the prompts. The password will not be displayed while typing.

### 10. Set up Neo4j constraints

In the Neo4j Aura Query editor, run these queries:

```cypher
CREATE CONSTRAINT task_app_user_id_unique IF NOT EXISTS
FOR (u:TaskAppUser)
REQUIRE u.django_id IS UNIQUE
```

```cypher
CREATE CONSTRAINT task_app_task_id_unique IF NOT EXISTS
FOR (t:TaskAppTask)
REQUIRE t.django_id IS UNIQUE
```

These constraints prevent duplicate `django_id` values for nodes with the respective labels. If duplicate nodes already exist, resolve them before creating the constraints.

### 11. Build the initial Neo4j graph

**Stop the graph worker and all processes that can change users or tasks** before running the rebuild. Do not run it concurrently with another rebuild or sync worker.

From the project root:

```powershell
python manage.py sync_user_graph
```

Despite its name, the current command rebuilds the graph for **all users and assigned tasks**. It does not take a user ID.

> **Warning:** This command deletes and recreates all Neo4j nodes labelled `TaskAppUser` or `TaskAppTask`, along with their connected relationships. Use these labels only for this project. SQLite records are not deleted.

The command reads a snapshot from SQLite and rebuilds the graph in a Neo4j transaction. Tasks without an assigned user are not included.

### 12. Install Angular dependencies

Open a terminal in the Angular project folder:

```powershell
cd E:\django_task_project\task-frontend
npm install
```

Use the actual project path on your machine.

### 13. Check the Angular proxy configuration

The `task-frontend/proxy.conf.json` file forwards Angular API requests to Django during local development:

```json
{
  "/api": {
    "target": "http://localhost:8000",
    "secure": false
  }
}
```

## Running the Application

Run Django, Angular, the priority service, and the graph sync worker in **separate terminals**. Activate the Python virtual environment in the Django, priority service, and worker terminals.

The commands below use Windows PowerShell. On macOS/Linux, activate the virtual environment with `source venv/bin/activate`.

### Terminal 1: Django development server

From the project root:

```powershell
cd E:\django_task_project
.\venv\Scripts\Activate.ps1
python manage.py runserver localhost:8000
```

Django admin:

```text
http://localhost:8000/admin/
```

Groq and Neo4j configuration is loaded from the project root's `.env` file.

### Terminal 2: Angular development server

From the Angular project folder:

```powershell
cd E:\django_task_project\task-frontend
npx ng serve --proxy-config=proxy.conf.json
```

Open the Angular application:

```text
http://localhost:4200/
```

Use `localhost` consistently for Angular and Django. The Angular development proxy forwards `/api/` requests to Django; the WebSocket connects directly to `localhost:8000`.

### Terminal 3: aiohttp priority service

From the project root:

```powershell
cd E:\django_task_project
.\venv\Scripts\Activate.ps1
python priority_service.py
```

The service listens locally at:

```text
http://127.0.0.1:8081/
```

The priority service must be running for **Check Priority**. If it is unavailable, the dashboard displays an error; other task features can still be used. The current AI assistant does not call this service.

> The service does not define a route for `/`, so opening its root URL in a browser returns 404. Its endpoint accepts POST requests at `/check-priority/`.

### Terminal 4: Neo4j graph sync worker

From the project root:

```powershell
cd E:\django_task_project
.\venv\Scripts\Activate.ps1
python manage.py run_graph_sync
```

Leave this terminal running. The worker reads queued events from SQLite and updates Neo4j.

**Run only one worker at a time.** Do not run `--once` or a graph rebuild while the continuous worker is running.

To stop the worker, press `Ctrl + C`. Events recorded while it is stopped remain in the queue and can be processed when it starts again.

> These server configurations are for local development, not production deployment. The Angular WebSocket URL is currently hardcoded for local development.

## How to Use

### As a User

1. Open `http://localhost:4200/` and create an account using a username, email, and password.
2. Add a task using the task form.
3. View your tasks on the dashboard.
4. Mark a task as completed or pending, or delete it.
5. View its assignment label and deadline, if available.
6. Click **Check Priority** to calculate its priority.
7. View notifications when an admin assigns you a task. Notifications are also saved for later if you are offline.
8. Mark notifications as read and check the unread count.
9. Use the **AI Task Assistant** link to open the separate assistant page.
10. Ask questions about your tasks or request a Neo4j graph summary.
11. Your successful chats are saved and shown when you return to the assistant page.

Tasks created by users through the task page are labelled **Self**. Use **Refresh Tasks** if needed to update the task list after an assignment.

### As an Administrator

1. Open `http://localhost:8000/admin/` and log in using a superuser or an appropriately authorized staff account.
2. Open **Tasks** and select **Add task**.
3. Select the user who should receive the task.
4. Enter the task details and an optional deadline.
5. Optionally enter an assignment label. When assigning a new task, the label defaults to **Admin** if left blank.
6. Save the task. The assigning admin account is recorded automatically.
7. To change or clear a deadline, edit the task in the admin panel and save it.

For local testing, open the normal user dashboard and admin panel in **different browsers or separate normal/private browser sessions**. This prevents one login from replacing the other.

## Django API Endpoints

Angular uses the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/csrf/` | Obtain a CSRF cookie |
| GET | `/api/session/` | Check the current session |
| POST | `/api/signup/` | Register and log in a user |
| POST | `/api/login/` | Log in a user |
| POST | `/api/logout/` | Log out the current user |
| GET | `/api/tasks/` | List the current user's tasks |
| POST | `/api/tasks/` | Create a task |
| POST | `/api/tasks/<id>/toggle/` | Toggle task completion |
| POST | `/api/tasks/<id>/delete/` | Delete a task |
| GET | `/api/tasks/<id>/priority/` | Check a task's priority |
| GET | `/api/notifications/` | List the current user's notifications |
| POST | `/api/notifications/<id>/read/` | Mark one of the current user's notifications as read |
| POST | `/api/assistant/chat/` | Send a message to the AI assistant |
| GET | `/api/assistant/history/` | Retrieve the current user's latest saved chat messages |

Graph summaries are requested through the existing assistant chat endpoint; there is no separate graph-summary API endpoint.

### Assistant Chat

Request:

```json
{
  "message": "Mere Neo4j graph ki summary dikhao"
}
```

Example successful response:

```json
{
  "reply": "Aapke task graph ki summary ye hai: ..."
}
```

The assistant chat endpoint requires an authenticated session, accepts a non-empty string of up to 2,000 characters, and is protected by Django's CSRF middleware.

### Assistant History

Example response:

```json
{
  "messages": [
    {
      "id": 1,
      "role": "user",
      "text": "Mere pending tasks dikhao",
      "created_at": "2026-07-23T10:00:00Z"
    },
    {
      "id": 2,
      "role": "assistant",
      "text": "Aapke pending tasks ye hain: ...",
      "created_at": "2026-07-23T10:00:01Z"
    }
  ]
}
```

The history endpoint requires authentication and returns up to the latest 100 messages belonging to the logged-in user, in chronological order.

### WebSocket Endpoint

```text
ws://localhost:8000/ws/tasks/notifications/
```

## Models

### Task

| Field | Purpose |
|---|---|
| `user` | User who owns or receives the task |
| `assigned_by` | Admin account recorded when a task is assigned |
| `assigned_by_label` | Display text such as Self, Admin, or Class Teacher |
| `title` | Task title |
| `description` | Optional task details |
| `is_completed` | Completion status |
| `created_at` | Task creation date and time |
| `deadline` | Optional deadline date |

The deadline stores a **date only**, not a specific time. Older tasks may have missing assignment information. The user field is currently optional.

### Notification

| Field | Purpose |
|---|---|
| `user` | User receiving the notification |
| `task` | Associated task, if still available |
| `message` | Notification text |
| `is_read` | Whether the notification has been read |
| `created_at` | Notification creation date and time |

### ChatMessage

| Field | Purpose |
|---|---|
| `user` | User who owns the chat message |
| `role` | Message sender: `user` or `assistant` |
| `text` | Message content |
| `created_at` | Message creation date and time |

Chat messages are stored as one history per user, rather than as separate named conversation threads.

### GraphSyncEvent

| Field | Purpose |
|---|---|
| `entity_type` | Entity type: `task` or `user` |
| `entity_id` | Django ID of the task or user to synchronize |
| `created_at` | Event creation date and time |

`entity_id` is stored as a number rather than a foreign key so the event can remain available after the original object is deleted.

## How It Works

### Angular and Django

1. Angular renders the login, signup, task dashboard, and assistant page.
2. Angular's `HttpClient` sends API requests to Django through the development proxy.
3. Django validates requests, manages sessions, and returns JSON responses.
4. Angular updates the displayed data based on those responses.

Django's existing template-based pages remain available through their original routes.

### Creating and Managing Tasks

A logged-in user submits the task form in Angular. Django validates it, assigns the current user as the owner, sets the assignment label to **Self**, and saves the task.

The task list is filtered by the logged-in user. Status changes and deletion check both the task ID and its owner.

### AI Task Assistant

1. A logged-in user opens the assistant page. Angular requests the user's latest saved messages.
2. The user enters a new message, and Angular sends it to Django's assistant endpoint.
3. Django validates the request and obtains the user ID from the authenticated session.
4. A custom LangGraph workflow runs a LangChain agent backed by a Groq chat model.
5. The agent can call `get_my_tasks` for up to 50 recent SQLite tasks or `get_my_graph_summary` for a Neo4j relationship summary.
6. The agent generates a response. The graph routes a non-empty text response to the reply node or an unexpected response to a fallback node.
7. After a successful response, Django saves the user message and assistant reply together and returns the reply as JSON.
8. Angular displays the reply.

```text
Angular assistant page
    ↓
Django assistant API
    ↓
LangGraph: run_agent
    ↓
LangChain agent + Groq
    ├── get_my_tasks → Django/SQLite, when called
    └── get_my_graph_summary → Neo4j IDs + SQLite verification, when called
    ↓
LangGraph conditional routing
    ├── Valid text → prepare_reply → save messages → response
    └── Unexpected or empty content → fallback/error response
```

Exceptions raised while running the assistant are handled by the API and return a generic error response. Failed requests are not saved as successful chat exchanges.

History is saved and displayed, but previous messages are **not included as context** in new model requests. The task-list tool sees at most the 50 most recent tasks, so answers based on that tool may not cover every task.

### Neo4j Graph and Synchronization

The graph uses the following structure:

```text
(:TaskAppUser {django_id: ...})
    -[:HAS_TASK]->
(:TaskAppTask {django_id: ..., title: ..., is_completed: ...})
```

1. SQLite remains the source of truth for users and tasks.
2. Normal task saves and deletes create `GraphSyncEvent` records through Django signals. User deletion is also queued.
3. A separate worker reads the oldest queued event and checks the current entity state in SQLite.
4. The worker creates, updates, or removes the corresponding Neo4j nodes and relationships.
5. After a successful Neo4j write, the worker removes the event from the queue.
6. If processing fails, the event remains queued and the continuous worker retries it.

For normal task saves, the task write and event creation run in the same SQLite transaction. If event creation fails, the task save can also fail or roll back. Neo4j writes happen separately, so the two databases are not updated in one distributed transaction.

A stopped worker or unavailable Neo4j instance can leave the graph temporarily stale. Bulk operations such as `QuerySet.update()` and `bulk_create()` can bypass normal save signals; use a controlled rebuild when reconciliation is needed.

### Graph Summary and Ownership Verification

The assistant's graph tool:

1. Uses the user ID from the authenticated Django session.
2. Queries Neo4j for task IDs linked to that user.
3. Reads the user's current task IDs and completion status from SQLite.
4. Counts only graph-linked tasks whose current ownership is verified in SQLite.
5. Reports missing or stale graph links when the two ID sets differ.

The graph sync flag compares **task IDs and relationships**, not every Neo4j task property. The counts use SQLite status values. Since the databases are queried separately, results are snapshots and can differ if tasks change during the request.

The agent is instructed to use the graph tool for graph-specific questions, but tool selection and natural-language wording can vary.

### Assignment Notifications

1. An admin creates a task for a user or changes its assigned user.
2. Django saves a notification for the assigned user.
3. After the database transaction commits, Django sends a live event to the user's Channels group.
4. If the dashboard is connected, it receives the event through a WebSocket and refreshes notifications.
5. If the user is offline, the saved notification remains available when they return.
6. The user can mark notifications as read and see the unread count.

The live WebSocket event is a delivery mechanism; the saved notification provides the offline history. The user can click **Refresh Tasks** to update the task list.

### Deadline-Based Priority

When the user clicks **Check Priority**:

1. Angular requests the Django priority endpoint.
2. Django checks authentication and task ownership.
3. The async Django view sends the task's deadline to the local aiohttp service.
4. The service uses a **Pydantic model and custom field validator** to validate and parse the deadline.
5. The service calculates priority and returns a JSON response.
6. Angular displays the result.

The service accepts a date string such as `2026-07-23`, or `null` for no deadline. A missing deadline is also treated as no deadline. Invalid deadline input returns an HTTP `400` response.

Priority is calculated using the current date in the `Asia/Kolkata` timezone:

| Deadline | Priority |
|---|---|
| Today or a past date | Urgent |
| Within the next 3 days | High |
| More than 3 days away | Normal |
| No deadline | No deadline |

Priority is calculated on request and is not stored in the database. The current calculation does not consider whether a task is completed.

## Neo4j Commands and Queries

### Process queued events once

Stop the continuous worker first, then run:

```powershell
python manage.py run_graph_sync --once
```

The command processes queued events and exits when the queue is empty. If processing fails, it stops with the event still pending.

### Rebuild the graph

Stop the worker and all user/task writes first:

```powershell
python manage.py sync_user_graph
```

This rebuilds the **entire project graph**, not just one user. It deletes the reserved Neo4j nodes and their relationships before recreating them from SQLite.

### View one user's graph

In Neo4j Aura's Query editor, replace `18` with the appropriate Django user ID:

```cypher
MATCH (u:TaskAppUser {django_id: 18})-[r:HAS_TASK]->(t:TaskAppTask)
RETURN u, r, t
```

Select the graph view in the query results if available.

### Count a user's graph-linked tasks

```cypher
MATCH (:TaskAppUser {django_id: 18})-[:HAS_TASK]->(t:TaskAppTask)
RETURN count(t) AS task_count
```

The Query editor provides direct database access. These example queries are for an authorized administrator; application users access their summary through the authenticated assistant instead.

## Logging

The priority service uses Python's built-in `logging` module.

- **INFO** messages record successful priority checks.
- **WARNING** messages record rejected requests, such as invalid JSON or deadline input.
- Logs are displayed in the priority service's console when it is run directly.

The service does not log task titles or usernames. Logging is currently configured for the local development service, not as a production logging setup.

The assistant endpoint logs the exception type when a request fails and returns a generic error to the client. The graph worker reports synchronization successes and error types in its terminal.

## Running Tests

The project includes automated tests for the aiohttp priority handler in `test_priority_service.py`.

From the project root, with the virtual environment active, run:

```powershell
python -m pytest -p no:aiohttp -v test_priority_service.py
```

The tests cover:

- A `null` or missing deadline.
- An invalid date string.
- A non-string deadline.
- A JSON list instead of an object.
- Priority rules for past, current, and future deadlines, including the three-day boundary.

The tests use a temporary aiohttp test server and the actual priority handler. They do not require the normal priority service to be running and do not access the Django database.

`monkeypatch` fixes the current date during priority tests, and `parametrize` runs the same test with multiple deadline cases.

> The test app registers the handler separately, so these tests do not directly test the original service app's route configuration, Django APIs, the AI assistant, Neo4j synchronization, notifications, or the Angular dashboard.

The command disables the `pytest-aiohttp` plugin for this test run because an async fixture setup error was observed when it was active in the development environment. The tests use aiohttp's `TestClient` and `TestServer` directly with `pytest-asyncio`.

### Manual Neo4j Checks

The following flows were manually exercised during development:

- Initial graph rebuild and task count.
- Task creation, status change, deletion, and reassignment.
- Continuous worker processing.
- Worker restart and processing of a pending event.
- Assistant graph summary.

These checks are not a substitute for automated tests or comprehensive security and failure testing.

## Security and Access

- Task APIs require users to be logged in.
- Users can view and manage only their own tasks through the regular task interface.
- The assistant endpoints require authentication. Chat history is filtered by the logged-in user.
- The assistant's task tool filters tasks using the user ID from the Django session.
- The graph summary tool uses the authenticated user ID and verifies current task ownership against SQLite.
- The assistant tools are read-only and do not accept a user ID from the model.
- User messages and task data returned by tools may be sent to Groq for processing. Avoid including sensitive information that should not leave the application.
- Selected user and task data, including task titles, is synchronized to Neo4j Aura. Review what data is appropriate to store in the cloud.
- Groq and Neo4j credentials are loaded from environment configuration, not frontend code. The local `.env` file must not be committed.
- Notification APIs filter notifications by the logged-in user.
- The priority endpoint checks authentication and task ownership.
- WebSocket connections check the user session and request origin.
- Angular obtains a CSRF cookie and sends the CSRF token with unsafe requests.
- Task status changes, deletion, and logout use POST requests.
- New user accounts do not automatically receive admin access.
- Signup checks for duplicate emails at the form level, ignoring case. This is not a database-level uniqueness guarantee.

## Current Limitations

- Users cannot edit tasks or manage deadlines from the regular task dashboard.
- The assistant is read-only.
- Saved chat history is not passed to the model as conversation context.
- Each user has one saved chat history; separate conversation threads are not implemented.
- The assistant page displays the latest 100 messages; older-message pagination is not implemented.
- Chats from before the history feature was added cannot be recovered.
- The assistant retrieves at most 50 recent tasks per `get_my_tasks` call; results and counts may be incomplete.
- The assistant depends on Groq availability, model access, and API limits. AI responses can be inaccurate.
- The Neo4j graph is eventually synchronized and may temporarily differ from SQLite.
- The graph worker must be started separately, and only one worker should run at a time.
- A repeatedly failing event remains at the front of the queue and can delay later events.
- Bulk operations can bypass sync signals and may require a controlled graph rebuild.
- A new user without tasks may not have a Neo4j user node until a task is synced or the graph is rebuilt.
- The graph rebuild deletes reserved nodes and their relationships; it must run with the worker and user/task writes stopped.
- The graph summary's sync check compares linked task IDs, not all graph properties.
- Email verification, email notifications, and password reset are not implemented.
- Existing users may have a blank email address.
- Deadline reminders are not implemented.
- The in-memory channel layer is intended for local development and does not share events between processes.
- The priority service must be running separately for priority checks.
- Automated tests currently focus on the priority handler, not the assistant, graph sync, notifications, or full application.
- Assignment labels are display text, not verified user roles.
- Older tasks may have missing owner or assignment information.
- The Angular WebSocket URL and development proxy target are configured for local development.

## Future Improvements

- Add automated tests for Neo4j synchronization, retries, reassignment, deletion, and user isolation.
- Improve graph reconciliation and worker monitoring.
- Add conversation context or LangGraph checkpoints for assistant memory.
- Add separate chat threads and pagination for older messages.
- Add a human-confirmed workflow for assistant-initiated task updates.
- Add task editing and deadline management for regular users.
- Add deadline reminders and overdue indicators.
- Add email notifications through a configured email provider.
- Add user-facing task filters.
- Implement role-based permissions.
- Expand automated test coverage to Django views, authentication, notifications, the assistant, Angular, and WebSockets.
- Configure production-ready deployment, secrets, logging, and a shared channel layer.

## Author

**Arpan**