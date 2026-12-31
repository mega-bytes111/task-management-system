import logging
from datetime import date, datetime
from zoneinfo import ZoneInfo

from aiohttp import web
from pydantic import BaseModel, ValidationError, field_validator


logger = logging.getLogger(__name__)


class PriorityInput(BaseModel):
    deadline: date | None = None

    @field_validator("deadline", mode="before")
    @classmethod
    def validate_deadline(cls, value):
        if value is None:
            return None

        if not isinstance(value, str):
            raise ValueError("Deadline must be a date string")

        try:
            return date.fromisoformat(value)
        except ValueError:
            raise ValueError("Invalid deadline date") from None


@web.middleware
async def request_logging_middleware(request, handler):
    response = await handler(request)

    logger.info(
        "Request completed: %s %s -> %s",
        request.method,
        request.path,
        response.status,
    )

    return response


async def check_priority(request):
    try:
        data = await request.json()
    except (ValueError, UnicodeDecodeError):
        logger.warning("Priority request rejected: invalid JSON")

        return web.json_response(
            {"error": "Invalid JSON"},
            status=400,
        )

    if not isinstance(data, dict):
        logger.warning("Priority request rejected: expected a JSON object")

        return web.json_response(
            {"error": "Expected a JSON object"},
            status=400,
        )

    try:
        priority_input = PriorityInput.model_validate(data)
    except ValidationError as error:
        first_error = error.errors()[0]
        message = first_error["msg"]

        # Pydantic ValueError messages ke start mein "Value error, " add karta hai.
        prefix = "Value error, "
        if message.startswith(prefix):
            message = message[len(prefix):]

        logger.warning("Priority request rejected: deadline validation failed")

        return web.json_response({"error": message}, status=400)

    deadline = priority_input.deadline

    if deadline is None:
        logger.info("Priority checked: no deadline")

        return web.json_response({"priority": "No deadline"})

    today = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    days_remaining = (deadline - today).days

    if days_remaining <= 0:
        priority = "Urgent"
    elif days_remaining <= 3:
        priority = "High"
    else:
        priority = "Normal"

    logger.info("Priority calculated: %s", priority)

    return web.json_response({"priority": priority})


app = web.Application(
    client_max_size=1024,
    middlewares=[request_logging_middleware],
)
app.router.add_post("/check-priority/", check_priority)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    web.run_app(app, host="127.0.0.1", port=8081)