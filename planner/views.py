from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from planner.user import User
from planner.team import Team
from planner.project_board import ProjectBoard


user_api = User()
team_api = Team()
board_api = ProjectBoard()


def api_view(handler, method="POST", success_status=200):
    """Convert a planner method into a Django HTTP view."""

    @csrf_exempt
    def view(request):

        if request.method != method:
            response = JsonResponse(
                {"error": f"Only {method} method is allowed"},
                status=405
            )
            response["Allow"] = method
            return response

        try:

            if method == "GET":
                result = handler()

            else:
                request_data = request.body.decode("utf-8")
                result = handler(request_data)

            return HttpResponse(
                result,
                content_type="application/json",
                status=success_status
            )

        except ValueError as error:

            return JsonResponse(
                {"error": str(error)},
                status=400
            )

    return view


# User Management APIs

create_user = api_view(
    user_api.create_user, success_status=201
)

list_users = api_view(
    user_api.list_users, method="GET"
)

describe_user = api_view(user_api.describe_user)

update_user = api_view(user_api.update_user)

get_user_teams = api_view(user_api.get_user_teams)


# Team Management APIs

create_team = api_view(
    team_api.create_team, success_status=201
)

list_teams = api_view(
    team_api.list_teams, method="GET"
)

describe_team = api_view(team_api.describe_team)

update_team = api_view(team_api.update_team)

add_users_to_team = api_view(
    team_api.add_users_to_team
)

remove_users_from_team = api_view(
    team_api.remove_users_from_team
)

list_team_users = api_view(
    team_api.list_team_users
)


# Board and Task Management APIs

create_board = api_view(
    board_api.create_board, success_status=201
)

close_board = api_view(board_api.close_board)

add_task = api_view(
    board_api.add_task, success_status=201
)

update_task_status = api_view(
    board_api.update_task_status
)

list_boards = api_view(board_api.list_boards)

export_board = api_view(board_api.export_board)
