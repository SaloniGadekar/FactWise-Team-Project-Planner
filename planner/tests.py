import json
import tempfile
from pathlib import Path
from unittest.mock import patch
from datetime import datetime, timezone

from django.test import SimpleTestCase

from planner.user import User
from planner.team import Team
from planner.project_board import ProjectBoard


class PlannerTests(SimpleTestCase):

    def setUp(self):
        # Create isolated temporary storage
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        storage_patch = patch(
            "planner.storage.DB_DIR",
            Path(self.temp_dir.name)
        )

        storage_patch.start()
        self.addCleanup(storage_patch.stop)

        self.user_api = User()
        self.team_api = Team()
        self.board_api = ProjectBoard()

        self.creation_time = datetime.now(
            timezone.utc
        ).isoformat()

    # Helper methods

    def create_user(self, name="testuser"):
        response = self.user_api.create_user(
            json.dumps({
                "name": name,
                "display_name": "Test User"
            })
        )
        return json.loads(response)["id"]

    def create_team(self):
        user_id = self.create_user()

        response = self.team_api.create_team(
            json.dumps({
                "name": "Test Team",
                "description": "Testing team",
                "admin": user_id
            })
        )

        return json.loads(response)["id"], user_id

    def create_board(self):
        team_id, user_id = self.create_team()

        response = self.board_api.create_board(
            json.dumps({
                "name": "Test Board",
                "description": "Testing board",
                "team_id": team_id,
                "creation_time": self.creation_time
            })
        )

        return json.loads(response)["id"], team_id, user_id

    def create_task(self, board_id, user_id):
        response = self.board_api.add_task(
            json.dumps({
                "board_id": board_id,
                "title": "Test Task",
                "description": "Testing task",
                "user_id": user_id,
                "creation_time": self.creation_time
            })
        )

        return json.loads(response)["id"]

    # ==========================
    # USER MANAGEMENT TESTS
    # ==========================

    def test_create_user(self):
        user_id = self.create_user()
        self.assertTrue(user_id)

    def test_list_users(self):
        self.create_user()

        users = json.loads(
            self.user_api.list_users()
        )

        self.assertEqual(len(users), 1)
        self.assertEqual(users[0]["name"], "testuser")

    def test_duplicate_username(self):
        self.create_user()

        with self.assertRaises(ValueError):
            self.create_user()

    def test_invalid_username_length(self):
        with self.assertRaises(ValueError):
            self.create_user("a" * 65)

    def test_invalid_json(self):
        with self.assertRaises(ValueError):
            self.user_api.create_user("invalid json")

    def test_missing_user_fields(self):
        with self.assertRaises(ValueError):
            self.user_api.create_user(
                json.dumps({"name": "testuser"})
            )

    def test_describe_user(self):
        user_id = self.create_user()

        result = json.loads(
            self.user_api.describe_user(
                json.dumps({"id": user_id})
            )
        )

        self.assertEqual(result["name"], "testuser")

    def test_invalid_user_id(self):
        with self.assertRaises(ValueError):
            self.user_api.describe_user(
                json.dumps({"id": "invalid-id"})
            )

    def test_update_user(self):
        user_id = self.create_user()

        self.user_api.update_user(
            json.dumps({
                "id": user_id,
                "user": {
                    "name": "testuser",
                    "display_name": "Updated User"
                }
            })
        )

        users = json.loads(
            self.user_api.list_users()
        )

        self.assertEqual(
            users[0]["display_name"],
            "Updated User"
        )

    def test_username_cannot_change(self):
        user_id = self.create_user()

        with self.assertRaises(ValueError):
            self.user_api.update_user(
                json.dumps({
                    "id": user_id,
                    "user": {
                        "name": "newusername",
                        "display_name": "Test User"
                    }
                })
            )

    def test_user_without_teams(self):
        user_id = self.create_user()

        teams = json.loads(
            self.user_api.get_user_teams(
                json.dumps({"id": user_id})
            )
        )

        self.assertEqual(teams, [])

    # ==========================
    # TEAM MANAGEMENT TESTS
    # ==========================

    def test_create_team(self):
        team_id, user_id = self.create_team()
        self.assertTrue(team_id)

    def test_list_teams(self):
        self.create_team()

        teams = json.loads(
            self.team_api.list_teams()
        )

        self.assertEqual(len(teams), 1)

    def test_duplicate_team_name(self):
        team_id, user_id = self.create_team()

        with self.assertRaises(ValueError):
            self.team_api.create_team(
                json.dumps({
                    "name": "Test Team",
                    "description": "Duplicate team",
                    "admin": user_id
                })
            )

    def test_describe_team(self):
        team_id, user_id = self.create_team()

        team = json.loads(
            self.team_api.describe_team(
                json.dumps({"id": team_id})
            )
        )

        self.assertEqual(team["name"], "Test Team")

    def test_update_team(self):
        team_id, user_id = self.create_team()

        self.team_api.update_team(
            json.dumps({
                "id": team_id,
                "team": {
                    "name": "Updated Team",
                    "description": "Updated description",
                    "admin": user_id
                }
            })
        )

        team = json.loads(
            self.team_api.describe_team(
                json.dumps({"id": team_id})
            )
        )

        self.assertEqual(team["name"], "Updated Team")

    def test_add_users_to_team(self):
        team_id, admin_id = self.create_team()
        member_id = self.create_user("member")

        self.team_api.add_users_to_team(
            json.dumps({
                "id": team_id,
                "users": [member_id]
            })
        )

        members = json.loads(
            self.team_api.list_team_users(
                json.dumps({"id": team_id})
            )
        )

        self.assertIn(
            member_id,
            [member["id"] for member in members]
        )

    def test_remove_users_from_team(self):
        team_id, admin_id = self.create_team()
        member_id = self.create_user("member")

        request = json.dumps({
            "id": team_id,
            "users": [member_id]
        })

        self.team_api.add_users_to_team(request)
        self.team_api.remove_users_from_team(request)

        members = json.loads(
            self.team_api.list_team_users(
                json.dumps({"id": team_id})
            )
        )

        self.assertNotIn(
            member_id,
            [member["id"] for member in members]
        )

    def test_user_team_membership(self):
        team_id, admin_id = self.create_team()
        member_id = self.create_user("member")

        self.team_api.add_users_to_team(
            json.dumps({
                "id": team_id,
                "users": [member_id]
            })
        )

        teams = json.loads(
            self.user_api.get_user_teams(
                json.dumps({"id": member_id})
            )
        )

        self.assertEqual(len(teams), 1)
        self.assertEqual(teams[0]["name"], "Test Team")

    def test_team_member_limit(self):
        team_id, user_id = self.create_team()

        with self.assertRaises(ValueError):
            self.team_api.add_users_to_team(
                json.dumps({
                    "id": team_id,
                    "users": [user_id] * 51
                })
            )

    # ==========================
    # BOARD AND TASK TESTS
    # ==========================

    def test_create_board(self):
        board_id, team_id, user_id = self.create_board()
        self.assertTrue(board_id)

    def test_list_open_boards(self):
        board_id, team_id, user_id = self.create_board()

        boards = json.loads(
            self.board_api.list_boards(
                json.dumps({"id": team_id})
            )
        )

        self.assertEqual(len(boards), 1)
        self.assertEqual(boards[0]["id"], board_id)

    def test_duplicate_board_name(self):
        board_id, team_id, user_id = self.create_board()

        with self.assertRaises(ValueError):
            self.board_api.create_board(
                json.dumps({
                    "name": "Test Board",
                    "description": "Duplicate board",
                    "team_id": team_id,
                    "creation_time": self.creation_time
                })
            )

    def test_add_task(self):
        board_id, team_id, user_id = self.create_board()

        task_id = self.create_task(board_id, user_id)

        self.assertTrue(task_id)

    def test_duplicate_task_title(self):
        board_id, team_id, user_id = self.create_board()

        self.create_task(board_id, user_id)

        with self.assertRaises(ValueError):
            self.create_task(board_id, user_id)

    def test_invalid_task_status(self):
        board_id, team_id, user_id = self.create_board()
        task_id = self.create_task(board_id, user_id)

        with self.assertRaises(ValueError):
            self.board_api.update_task_status(
                json.dumps({
                    "id": task_id,
                    "status": "INVALID"
                })
            )

    def test_cannot_close_incomplete_board(self):
        board_id, team_id, user_id = self.create_board()

        self.create_task(board_id, user_id)

        with self.assertRaises(ValueError):
            self.board_api.close_board(
                json.dumps({"id": board_id})
            )

    def test_complete_task_and_close_board(self):
        board_id, team_id, user_id = self.create_board()
        task_id = self.create_task(board_id, user_id)

        self.board_api.update_task_status(
            json.dumps({
                "id": task_id,
                "status": "COMPLETE"
            })
        )

        self.board_api.close_board(
            json.dumps({"id": board_id})
        )

        boards = json.loads(
            self.board_api.list_boards(
                json.dumps({"id": team_id})
            )
        )

        self.assertEqual(boards, [])

    def test_cannot_add_task_to_closed_board(self):
        board_id, team_id, user_id = self.create_board()
        task_id = self.create_task(board_id, user_id)

        self.board_api.update_task_status(
            json.dumps({
                "id": task_id,
                "status": "COMPLETE"
            })
        )

        self.board_api.close_board(
            json.dumps({"id": board_id})
        )

        with self.assertRaises(ValueError):
            self.board_api.add_task(
                json.dumps({
                    "board_id": board_id,
                    "title": "Another Task",
                    "description": "Closed board test",
                    "user_id": user_id,
                    "creation_time": self.creation_time
                })
            )

    # ==========================
    # HTTP API TESTS
    # ==========================

    def test_http_get_users(self):
        self.create_user()

        response = self.client.get("/api/users/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    def test_http_create_user(self):
        response = self.client.post(
            "/api/users/create/",
            data=json.dumps({
                "name": "httpuser",
                "display_name": "HTTP User"
            }),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertIn("id", response.json())

    def test_http_invalid_request(self):
        response = self.client.post(
            "/api/users/create/",
            data=json.dumps({"name": "incomplete"}),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

    def test_http_wrong_method(self):
        response = self.client.get(
            "/api/users/create/"
        )

        self.assertEqual(response.status_code, 405)

    # ==========================
    # BOARD EXPORT TEST
    # ==========================

    def test_export_board(self):
        board_id, team_id, user_id = self.create_board()

        task_id = self.create_task(board_id, user_id)

        self.board_api.update_task_status(
            json.dumps({
                "id": task_id,
                "status": "COMPLETE"
            })
        )

        export_dir = Path(self.temp_dir.name) / "out"

        with patch("planner.project_board.OUT_DIR", export_dir):

            result = json.loads(
                self.board_api.export_board(
                    json.dumps({"id": board_id})
                )
            )

            self.assertIn("out_file", result)

            file_path = export_dir / result["out_file"]

            self.assertTrue(file_path.exists())
            self.assertEqual(file_path.suffix, ".txt")

            content = file_path.read_text(encoding="utf-8")

            self.assertIn("PROJECT BOARD REPORT", content)
            self.assertIn("Test Board", content)
            self.assertIn("Test Task", content)
            self.assertIn("Test User", content)
            self.assertIn("100.0%", content)
        