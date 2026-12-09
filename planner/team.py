import json
import uuid
from datetime import datetime, timezone

from team_base import TeamBase

from planner.storage import (
    read_data,
    write_data,
    storage_lock
)

from planner.validators import (
    parse_request,
    require_fields,
    validate_string,
    validate_list,
    find_by_id
)


class Team(TeamBase):

    # 1. Create Team
    def create_team(self, request: str) -> str:
        """Create a new team and return its unique ID."""

        data = parse_request(request)

        require_fields(
            data, ["name", "description", "admin"]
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

        admin = validate_string(
            data["admin"], "admin"
        )

        with storage_lock:

            users = read_data("users.json")

            find_by_id(users, admin, "User")

            teams = read_data("teams.json")

            for team in teams:
                if team["name"] == name:
                    raise ValueError(
                        "Team name already exists"
                    )

            new_team = {
                "id": str(uuid.uuid4()),
                "name": name,
                "description": description,
                "admin": admin,
                "members": [admin],
                "creation_time": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            teams.append(new_team)

            write_data("teams.json", teams)

        return json.dumps({"id": new_team["id"]})


    # 2. List Teams
    def list_teams(self) -> str:
        """Return all available teams."""

        teams = read_data("teams.json")

        result = []

        for team in teams:
            result.append({
                "name": team["name"],
                "description": team["description"],
                "creation_time": team["creation_time"],
                "admin": team["admin"]
            })

        return json.dumps(result)


    # 3. Describe Team
    def describe_team(self, request: str) -> str:
        """Return details of a specific team."""

        data = parse_request(request)

        require_fields(data, ["id"])

        teams = read_data("teams.json")

        team = find_by_id(
            teams, data["id"], "Team"
        )

        result = {
            "name": team["name"],
            "description": team["description"],
            "creation_time": team["creation_time"],
            "admin": team["admin"]
        }

        return json.dumps(result)


    # 4. Update Team
    def update_team(self, request: str) -> str:
        """Update an existing team's information."""

        data = parse_request(request)

        require_fields(data, ["id", "team"])

        updated_team = data["team"]

        require_fields(
            updated_team,
            ["name", "description", "admin"]
        )

        name = validate_string(
            updated_team["name"], "name", 64
        )

        description = validate_string(
            updated_team["description"],
            "description",
            128,
            allow_empty=True
        )

        admin = validate_string(
            updated_team["admin"], "admin"
        )

        with storage_lock:

            teams = read_data("teams.json")
            users = read_data("users.json")

            team = find_by_id(
                teams, data["id"], "Team"
            )

            find_by_id(users, admin, "User")

            for existing_team in teams:

                if (
                    existing_team["name"] == name
                    and existing_team["id"] != team["id"]
                ):
                    raise ValueError(
                        "Team name already exists"
                    )

            team["name"] = name
            team["description"] = description
            team["admin"] = admin

            if admin not in team["members"]:
                team["members"].append(admin)

            write_data("teams.json", teams)

        return json.dumps({})


    # 5. Add Users to Team
    def add_users_to_team(self, request: str) -> str:
        """Add registered users to a team."""

        data = parse_request(request)

        require_fields(data, ["id", "users"])

        user_ids = validate_list(
            data["users"], "users", 50
        )

        with storage_lock:

            teams = read_data("teams.json")
            users = read_data("users.json")

            team = find_by_id(
                teams, data["id"], "Team"
            )

            # Validate every user before making changes
            for user_id in user_ids:
                find_by_id(users, user_id, "User")

            # Add only users who are not already members
            for user_id in user_ids:

                if user_id not in team["members"]:
                    team["members"].append(user_id)

            write_data("teams.json", teams)

        return json.dumps({})


    # 6. Remove Users from Team
    def remove_users_from_team(self, request: str) -> str:
        """Remove members from a team."""

        data = parse_request(request)

        require_fields(data, ["id", "users"])

        user_ids = validate_list(
            data["users"], "users", 50
        )

        with storage_lock:

            teams = read_data("teams.json")
            users = read_data("users.json")

            team = find_by_id(
                teams, data["id"], "Team"
            )

            # Validate all users before removing anyone
            for user_id in user_ids:

                find_by_id(users, user_id, "User")

                if user_id == team["admin"]:
                    raise ValueError(
                        "Team admin cannot be removed"
                    )

                if user_id not in team["members"]:
                    raise ValueError(
                        "User is not a member of this team"
                    )

            team["members"] = [
                member_id
                for member_id in team["members"]
                if member_id not in user_ids
            ]

            write_data("teams.json", teams)

        return json.dumps({})


    # 7. List Team Users
    def list_team_users(self, request: str) -> str:
        """Return details of all members of a team."""

        data = parse_request(request)

        require_fields(data, ["id"])

        with storage_lock:

            teams = read_data("teams.json")
            users = read_data("users.json")

            team = find_by_id(
                teams, data["id"], "Team"
            )

            member_ids = set(team["members"])

            result = []

            for user in users:

                if user["id"] in member_ids:

                    result.append({
                        "id": user["id"],
                        "name": user["name"],
                        "display_name": user["display_name"]
                    })

        return json.dumps(result)

