import json
import uuid
from datetime import datetime, timezone

from user_base import UserBase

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


class User(UserBase):

    # 1. Create User
    def create_user(self, request: str) -> str:
        """Create a new user and return its unique ID."""

        data = parse_request(request)

        require_fields(data, ["name", "display_name"])

        name = validate_string(data["name"], "name", 64)

        display_name = validate_string(
            data["display_name"], "display_name", 64
        )

        with storage_lock:

            users = read_data("users.json")

            for user in users:
                if user["name"] == name:
                    raise ValueError("Username already exists")

            new_user = {
                "id": str(uuid.uuid4()),
                "name": name,
                "display_name": display_name,
                "creation_time": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            users.append(new_user)

            write_data("users.json", users)

        return json.dumps({"id": new_user["id"]})


    # 2. List Users
    def list_users(self) -> str:
        """Return a list of all registered users."""

        users = read_data("users.json")

        result = []

        for user in users:
            result.append({
                "name": user["name"],
                "display_name": user["display_name"],
                "creation_time": user["creation_time"]
            })

        return json.dumps(result)


    # 3. Describe User
    def describe_user(self, request: str) -> str:
        """Return details of a specific user."""

        data = parse_request(request)

        require_fields(data, ["id"])

        users = read_data("users.json")

        user = find_by_id(users, data["id"], "User")

        result = {
            "name": user["name"],
            "description": user.get("description", ""),
            "creation_time": user["creation_time"]
        }

        return json.dumps(result)


    # 4. Update User
    def update_user(self, request: str) -> str:
        """Update an existing user's display name."""

        data = parse_request(request)

        require_fields(data, ["id", "user"])

        updated_user = data["user"]

        require_fields(
            updated_user, ["name", "display_name"]
        )

        name = validate_string(
            updated_user["name"], "name", 64
        )

        display_name = validate_string(
            updated_user["display_name"],
            "display_name",
            128
        )

        with storage_lock:

            users = read_data("users.json")

            user = find_by_id(users, data["id"], "User")

            if user["name"] != name:
                raise ValueError("Username cannot be changed")

            user["display_name"] = display_name

            write_data("users.json", users)

        return json.dumps({})


    # 5. Get User Teams
    def get_user_teams(self, request: str) -> str:
        """Return all teams associated with a user."""

        data = parse_request(request)

        require_fields(data, ["id"])

        user_id = data["id"]

        with storage_lock:

            users = read_data("users.json")

            find_by_id(users, user_id, "User")

            teams = read_data("teams.json")

            result = []

            for team in teams:

                if (user_id in team.get("members", [])
                        or user_id == team["admin"]):

                    result.append({
                        "name": team["name"],
                        "description": team["description"],
                        "creation_time": team["creation_time"]
                    })

        return json.dumps(result)
