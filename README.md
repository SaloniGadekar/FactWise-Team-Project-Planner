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

- Python                
- Django                
- JSON                
- UUID                  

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

