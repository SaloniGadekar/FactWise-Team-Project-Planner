# FactWise | Team Project Planner

## Overview

Team Project Planner is a Django-based backend application designed to manage users, teams, project boards, and tasks. It implements the provided abstract base classes through a modular architecture, supporting JSON-based APIs, input validation, persistent local storage, and project board reporting.

The implementation focuses on simplicity, clean abstractions, maintainability, and reliable handling of application constraints.

## Key Features

- **User Management:** Create, retrieve, update, and list users.
- **Team Management:** Create teams, assign administrators, and manage team members.
- **Project Boards:** Create and manage team-specific project boards.
- **Task Management:** Assign tasks and track their progress.
- **Board Closure:** Close boards only when all associated tasks are complete.
- **Report Generation:** Export project boards as structured TXT reports with completion statistics.
- **Data Persistence:** Store application data locally using JSON files.
- **Validation and Testing:** Handle invalid inputs, business constraints, and edge cases.

## Technology Stack

| Technology            | Purpose                             |
| --------------------- | ----------------------------------- |
| Python                | Core application logic              |
| Django                | Backend framework and API routing   |
| JSON                  | Data exchange and local persistence |
| UUID                  | Unique identifier generation        |
| Threading             | In-process synchronization          |
| Django SimpleTestCase | Automated testing                   |

## Project Structure

```text
factwise-python/
├── config/                 # Django configuration
├── planner/
│   ├── user.py             # User management
│   ├── team.py             # Team management
│   ├── project_board.py    # Board and task management
│   ├── storage.py          # File persistence
│   ├── validators.py       # Input validation
│   ├── views.py            # HTTP request handling
│   ├── urls.py             # API routing
│   └── tests.py            # Automated tests
├── db/                     # Application data
├── out/                    # Exported board reports
├── user_base.py
├── team_base.py
├── project_board_base.py
├── manage.py
├── requirements.txt
├── ProblemStatement.md
├── .gitignore
└── README.md
```

The `db/` and `out/` directories are created automatically when required.

## Getting Started

### 1. Create a virtual environment

```bash
python -m venv venv
```

### 2. Activate the environment

**Windows (PowerShell):**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the application

```bash
python manage.py runserver
```

The API server runs at `http://127.0.0.1:8000`.

To view existing users, visit:

`http://127.0.0.1:8000/api/users/`

This is an API-only backend application. No frontend or database migrations are required.

## API Reference

### User Management

| Method | Endpoint               | Description             |
| ------ | ---------------------- | ----------------------- |
| POST   | `/api/users/create/`   | Create a user           |
| GET    | `/api/users/`          | List all users          |
| POST   | `/api/users/describe/` | Retrieve user details   |
| POST   | `/api/users/update/`   | Update user information |
| POST   | `/api/users/teams/`    | Retrieve user teams     |

### Team Management

| Method | Endpoint                   | Description             |
| ------ | -------------------------- | ----------------------- |
| POST   | `/api/teams/create/`       | Create a team           |
| GET    | `/api/teams/`              | List all teams          |
| POST   | `/api/teams/describe/`     | Retrieve team details   |
| POST   | `/api/teams/update/`       | Update team information |
| POST   | `/api/teams/add-users/`    | Add team members        |
| POST   | `/api/teams/remove-users/` | Remove team members     |
| POST   | `/api/teams/users/`        | List team members       |

### Board and Task Management

| Method | Endpoint                    | Description              |
| ------ | --------------------------- | ------------------------ |
| POST   | `/api/boards/create/`       | Create a project board   |
| POST   | `/api/boards/close/`        | Close a completed board  |
| POST   | `/api/boards/list/`         | List open boards         |
| POST   | `/api/boards/export/`       | Export a board report    |
| POST   | `/api/tasks/add/`           | Create and assign a task |
| POST   | `/api/tasks/update-status/` | Update task status       |

## Example API Usage

**Create a user**

`POST /api/users/create/`

Request:

```json
{
  "name": "demo_user",
  "display_name": "Demo User"
}
```

Response:

```json
{
  "id": "generated-user-uuid"
}
```

The API can be tested using Postman or PowerShell:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/users/create/" -Method Post -ContentType "application/json" -Body '{"name":"demo_user","display_name":"Demo User"}'
```

The concrete classes also support direct Python usage through the JSON-string interface defined in the original base classes.

## Application Architecture

```text
Client Request
      |
Django URL Routing
      |
HTTP Views
      |
Business Logic (User / Team / ProjectBoard)
      |
Validation and Storage Layer
      |
Local JSON Files
```

### Design Decisions

- **Modular architecture:** Separates business logic, HTTP handling, validation, and persistence to improve maintainability and testability.
- **Abstract class implementation:** Extends the provided base classes while preserving their JSON-based API contracts.
- **JSON persistence:** Provides lightweight local storage without requiring an external database.
- **Safe file operations:** Uses temporary files, atomic file replacement, and reentrant locks to reduce incomplete writes and synchronize operations within a single process.
- **UUID-based identifiers:** Generates unique resource identifiers without relying on database sequences.
- **Centralized validation:** Reduces code duplication and ensures consistent handling of invalid requests.

## Application Workflow

```text
Create Users → Create Team → Add Members
                    ↓
             Create Board
                    ↓
              Assign Tasks
                    ↓
           Update Task Status
                    ↓
              Close Board
                    ↓
              Export Report
```

Tasks support three statuses: `OPEN`, `IN_PROGRESS`, and `COMPLETE`.

## Assumptions

The following decisions address requirements that were not explicitly specified:

- Names are case-sensitive and required names cannot be blank. Empty descriptions are permitted.
- Team administrators are automatically included as members and cannot be removed while serving as administrators.
- Previous administrators remain team members after an administrator change.
- Duplicate membership additions are ignored, while removing a non-member raises an exception.
- The `add_task` request includes an additional `board_id` field to identify the target board. The `user_id` identifies the assigned user.
- Tasks can only be assigned to members of the corresponding team. Removing members does not alter existing task assignments.
- Newly created boards and tasks are marked as `OPEN`. Closed boards cannot accept new tasks or task status changes.
- Empty boards may be closed because they contain no incomplete tasks.
- User and team timestamps are generated in UTC. Board and task timestamps are supplied by the client and validated as non-empty strings.
- User descriptions default to an empty string because the creation API does not define a description field.
- Successful operations without a specified response format return `{}`.

## Error Handling

The application validates required fields, data types, character limits, uniqueness constraints, resource identifiers, team membership, and task status transitions.

| HTTP Status | Description                           |
| ----------- | ------------------------------------- |
| 200         | Successful operation                  |
| 201         | Resource created successfully         |
| 400         | Invalid input or constraint violation |
| 405         | Unsupported HTTP method               |

Invalid requests raise exceptions in the concrete implementations and return structured JSON errors through the HTTP layer.

## Board Export

Project boards can be exported as formatted TXT reports containing board details, assigned users, task descriptions, status-wise task grouping, and completion statistics.

Example:

```text
PROJECT BOARD REPORT
----------------------------------------
Board       : Website Development
Status      : OPEN
Total Tasks : 5
Completed   : 3
Progress    : [############--------] 60.0%
----------------------------------------
```

Generated reports are stored in the `out/` directory.

## Testing

Run the automated test suite:

```bash
python manage.py test planner -v 2
```

Run Django system checks:

```bash
python manage.py check
```

The test suite covers core operations, validation failures, business constraints, and selected HTTP endpoints. Temporary storage directories are used to isolate test data from actual application data.

## Limitations and Future Improvements

The current implementation is intended for small-scale, local project management. JSON storage requires full-file reads and writes, and synchronization is limited to a single application process.

Future enhancements may include database-backed persistence, authentication, authorization, pagination, and interactive API documentation. The current development configuration is not intended for production deployment.
