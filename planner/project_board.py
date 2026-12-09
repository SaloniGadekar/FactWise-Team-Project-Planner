import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from project_board_base import ProjectBoardBase

from planner.storage import (
    read_data,
    write_data,
    storage_lock
)

from planner.validators import (
    parse_request,
    require_fields,
    validate_string,
    find_by_id
)


BASE_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = BASE_DIR / "out"

VALID_TASK_STATUSES = {
    "OPEN",
    "IN_PROGRESS",
    "COMPLETE"
}


class ProjectBoard(ProjectBoardBase):

    # 1. Create Board
    def create_board(self, request: str) -> str:
        """Create a project board for an existing team."""

        data = parse_request(request)

        require_fields(
            data,
            ["name", "description", "team_id", "creation_time"]
        )

        name = validate_string(
            data["name"], "name", 64
        )

        description = validate_string(
            data["description"],
            "description",
            128,
            allow_empty=True
        )

        team_id = validate_string(
            data["team_id"], "team_id"
        )

        creation_time = validate_string(
            data["creation_time"], "creation_time"
        )

        with storage_lock:

            teams = read_data("teams.json")

            find_by_id(teams, team_id, "Team")

            boards = read_data("boards.json")

            for board in boards:
                if (
                    board["name"] == name
                    and board["team_id"] == team_id
                ):
                    raise ValueError(
                        "Board name already exists for this team"
                    )

            new_board = {
                "id": str(uuid.uuid4()),
                "name": name,
                "description": description,
                "team_id": team_id,
                "creation_time": creation_time,
                "status": "OPEN",
                "end_time": None
            }

            boards.append(new_board)

            write_data("boards.json", boards)

        return json.dumps({"id": new_board["id"]})


    # 2. Close Board
    def close_board(self, request: str) -> str:
        """Close a board only when all tasks are complete."""

        data = parse_request(request)

        require_fields(data, ["id"])

        with storage_lock:

            boards = read_data("boards.json")
            tasks = read_data("tasks.json")

            board = find_by_id(
                boards, data["id"], "Board"
            )

            if board["status"] == "CLOSED":
                raise ValueError(
                    "Board is already closed"
                )

            board_tasks = [
                task for task in tasks
                if task["board_id"] == board["id"]
            ]

            for task in board_tasks:

                if task["status"] != "COMPLETE":
                    raise ValueError(
                        "Cannot close board with incomplete tasks"
                    )

            board["status"] = "CLOSED"

            board["end_time"] = datetime.now(
                timezone.utc
            ).isoformat()

            write_data("boards.json", boards)

        return json.dumps({})


    # 3. Add Task
    def add_task(self, request: str) -> str:
        """Create a task on an open board."""

        data = parse_request(request)

        require_fields(
            data,
            [
                "board_id",
                "title",
                "description",
                "user_id",
                "creation_time"
            ]
        )

        board_id = validate_string(
            data["board_id"], "board_id"
        )

        title = validate_string(
            data["title"], "title", 64
        )

        description = validate_string(
            data["description"],
            "description",
            128,
            allow_empty=True
        )

        user_id = validate_string(
            data["user_id"], "user_id"
        )

        creation_time = validate_string(
            data["creation_time"], "creation_time"
        )

        with storage_lock:

            boards = read_data("boards.json")
            teams = read_data("teams.json")
            users = read_data("users.json")
            tasks = read_data("tasks.json")

            board = find_by_id(
                boards, board_id, "Board"
            )

            if board["status"] != "OPEN":
                raise ValueError(
                    "Tasks can only be added to an OPEN board"
                )

            find_by_id(users, user_id, "User")

            team = find_by_id(
                teams, board["team_id"], "Team"
            )

            if user_id not in team["members"]:
                raise ValueError(
                    "Assigned user must be a member of the team"
                )

            for task in tasks:

                if (
                    task["title"] == title
                    and task["board_id"] == board_id
                ):
                    raise ValueError(
                        "Task title already exists for this board"
                    )

            new_task = {
                "id": str(uuid.uuid4()),
                "board_id": board_id,
                "title": title,
                "description": description,
                "user_id": user_id,
                "creation_time": creation_time,
                "status": "OPEN"
            }

            tasks.append(new_task)

            write_data("tasks.json", tasks)

        return json.dumps({"id": new_task["id"]})


    # 4. Update Task Status
    def update_task_status(self, request: str) -> str:
        """Update the status of an existing task."""

        data = parse_request(request)

        require_fields(data, ["id", "status"])

        status = validate_string(
            data["status"], "status"
        )

        if status not in VALID_TASK_STATUSES:
            raise ValueError(
                "Status must be OPEN, IN_PROGRESS or COMPLETE"
            )

        with storage_lock:

            tasks = read_data("tasks.json")
            boards = read_data("boards.json")

            task = find_by_id(
                tasks, data["id"], "Task"
            )

            board = find_by_id(
                boards, task["board_id"], "Board"
            )

            if board["status"] == "CLOSED":
                raise ValueError(
                    "Cannot update tasks on a closed board"
                )

            task["status"] = status

            write_data("tasks.json", tasks)

        return json.dumps({})


    # 5. List Open Boards
    def list_boards(self, request: str) -> str:
        """Return all open boards belonging to a team."""

        data = parse_request(request)

        require_fields(data, ["id"])

        team_id = data["id"]

        with storage_lock:

            teams = read_data("teams.json")

            find_by_id(teams, team_id, "Team")

            boards = read_data("boards.json")

            result = []

            for board in boards:

                if (
                    board["team_id"] == team_id
                    and board["status"] == "OPEN"
                ):

                    result.append({
                        "id": board["id"],
                        "name": board["name"]
                    })

        return json.dumps(result)


    # 6. Export Board
    def export_board(self, request: str) -> str:
        """Export a readable project board report."""

        data = parse_request(request)

        require_fields(data, ["id"])

        with storage_lock:

            boards = read_data("boards.json")
            tasks = read_data("tasks.json")
            users = read_data("users.json")
            teams = read_data("teams.json")

            board = find_by_id(
                boards, data["id"], "Board"
            )

            team = find_by_id(
                teams, board["team_id"], "Team"
            )

            board_tasks = [
                task for task in tasks
                if task["board_id"] == board["id"]
            ]

            user_names = {
                user["id"]: user["display_name"]
                for user in users
            }

        total_tasks = len(board_tasks)

        completed_tasks = sum(
            1 for task in board_tasks
            if task["status"] == "COMPLETE"
        )

        progress = (
            completed_tasks / total_tasks * 100
            if total_tasks else 0
        )

        filled = int(progress / 5)

        progress_bar = (
            "#" * filled + "-" * (20 - filled)
        )

        lines = [
            "=" * 65,
            "              PROJECT BOARD REPORT",
            "=" * 65,
            f"Board       : {board['name']}",
            f"Board ID    : {board['id']}",
            f"Team        : {team['name']}",
            f"Description : {board['description']}",
            f"Status      : {board['status']}",
            f"Created At  : {board['creation_time']}",
            f"Closed At   : {board['end_time'] or 'Not closed'}",
            "-" * 65,
            f"Total Tasks : {total_tasks}",
            f"Completed   : {completed_tasks}",
            f"Progress    : [{progress_bar}] {progress:.1f}%",
            "=" * 65
        ]

        for status in [
            "OPEN",
            "IN_PROGRESS",
            "COMPLETE"
        ]:

            status_tasks = [
                task for task in board_tasks
                if task["status"] == status
            ]

            lines.append("")
            lines.append(
                f"{status} ({len(status_tasks)} tasks)"
            )
            lines.append("-" * 65)

            if not status_tasks:
                lines.append("No tasks")

            for index, task in enumerate(
                status_tasks, start=1
            ):

                assigned_user = user_names.get(
                    task["user_id"], task["user_id"]
                )

                lines.extend([
                    f"{index}. {task['title']}",
                    f"   Description : {task['description']}",
                    f"   Assigned To : {assigned_user}",
                    f"   Created At  : {task['creation_time']}",
                    ""
                ])

        lines.extend([
            "=" * 65,
            "                  END OF REPORT",
            "=" * 65
        ])

        OUT_DIR.mkdir(
            parents=True, exist_ok=True
        )

        filename = (
            f"board_{board['id']}_{uuid.uuid4().hex[:8]}.txt"
        )

        file_path = OUT_DIR / filename

        file_path.write_text(
            "\n".join(lines),
            encoding="utf-8"
        )

        return json.dumps({
            "out_file": filename
        })
