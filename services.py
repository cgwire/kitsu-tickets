from sqlalchemy import or_

from zou.app.services import permissions_service, user_service
from zou.app.services.persons_service import get_current_user
from zou.app.utils import permissions

from .models import Ticket


def check_ticket_access(project_id):
    # A ticket without project is studio-wide: any logged user sees it.
    if project_id:
        permissions_service.check_project_access(project_id)


def get_all_tickets():
    if permissions.has_admin_permissions():
        return Ticket.get_all()
    return Ticket.query.filter(
        or_(
            Ticket.project_id.is_(None),
            Ticket.project_id.in_(user_service.get_project_ids()),
        )
    ).all()


def get_ticket(ticket_id):
    return Ticket.get(ticket_id)


def create_ticket(data):
    person_id = get_current_user()["id"]
    return Ticket.create(
        title=data["title"],
        text=data["text"],
        status=data.get("status", "open"),
        task_id=data["task_id"],
        person_id=person_id,
        assignee_id=data.get("assignee_id"),
        project_id=data.get("project_id"),
        episode_id=data.get("episode_id"),
    )


def update_ticket(ticket, data):
    ticket.update(data)
    return ticket


def delete_ticket(ticket):
    ticket.delete()
