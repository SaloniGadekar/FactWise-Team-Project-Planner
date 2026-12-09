import json


def parse_request(request):
    """Convert a JSON request string into a dictionary."""

    if not isinstance(request, str):
        raise ValueError("Request must be a JSON string")

    try:
        data = json.loads(request)
    except json.JSONDecodeError as error:
        raise ValueError("Invalid JSON request") from error

    if not isinstance(data, dict):
        raise ValueError("Request must contain a JSON object")

    return data


def require_fields(data, fields):
    """Check whether all required fields are present."""

    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")

    for field in fields:
        if field not in data:
            raise ValueError(f"Missing required field: {field}")


def validate_string(value, field_name, max_length=None,
                    allow_empty=False):
    """Validate string type, emptiness and length."""

    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string")

    if not allow_empty and not value.strip():
        raise ValueError(f"{field_name} cannot be empty")

    if max_length is not None and len(value) > max_length:
        raise ValueError(
            f"{field_name} cannot exceed {max_length} characters"
        )

    return value


def validate_list(value, field_name, max_items=None):
    """Validate list type and maximum number of items."""

    if not isinstance(value, list):
        raise ValueError(f"{field_name} must be a list")

    if max_items is not None and len(value) > max_items:
        raise ValueError(
            f"{field_name} cannot exceed {max_items} items"
        )

    return value


def find_by_id(records, record_id, entity_name):
    """Find a record using its unique ID."""

    validate_string(record_id, "id")

    for record in records:
        if record["id"] == record_id:
            return record

    raise ValueError(f"{entity_name} not found: {record_id}")
