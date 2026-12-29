
from datetime import datetime
from typing import Any

from app.modules.packages.model import Package


def build_package_context(package: Package) -> dict[str, Any]:
    """
    Return only non-personal tracking information.

    Never expose client, recipient, delivery person,
    comments, addresses, phone numbers or emails.
    """

    created_at = package.created_at

    if isinstance(created_at, datetime):
        created_at_value = created_at.isoformat()
    else:
        created_at_value = str(created_at)

    return {
        "tracking_number": package.tracking_number,
        "status": package.status,
        "destination_city": package.destination_city,
        "priority": package.priority,
        "created_at": created_at_value,
    }
