from uuid import uuid4

from dependency_injector.wiring import Provide, inject
from deps_message_flow.events.common import DomainEvent
from deps_message_flow.events.publisher import DomainEventPublisher
from fastapi import APIRouter, Depends, status

from deps_template.constants import TEMPLATE_AGGREGATION
from deps_template.containers import Containers

from .endpoint_marker import MarkerRoute
from .endpoint_visibility import Visibility

__all__ = ["debug_router"]

debug_router = APIRouter(tags=["Debug"], route_class=MarkerRoute)


@debug_router.get(
    "/debug/500",
    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    openapi_extra={"visibility": Visibility.INTERNAL},
)
def raise_internal_server_error():
    raise ValueError()


@debug_router.post(
    "/debug/event",
    openapi_extra={"visibility": Visibility.INTERNAL},
)
@inject
def post_debug_event(
    domain_event_publisher: DomainEventPublisher = Depends(Provide[Containers.domain_event_publisher]),
):
    domain_event_publisher.publish(TEMPLATE_AGGREGATION, uuid4().hex, [DomainEvent()])
