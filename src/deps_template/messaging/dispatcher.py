import logging

from deps_message_flow.commands.consumer import (
    CommandDispatcher,
    CommandHandlersBuilder,
)
from deps_message_flow.events.subscriber import (
    DomainEventDispatcher,
    DomainEventHandlersBuilder,
)
from deps_message_flow.messaging.consumer import IMessageConsumer
from deps_message_flow.messaging.producer import IMessageProducer

from deps_template.constants import (
    COMMANDS_QUEUE,
    DOCUMENT_TYPE_EXCHANGER,
    DOCUMENTS_AGGREGATION,
    EXTRACTOR_AGGREGATION,
    GROUP_AGGREGATION,
    TEMPLATE_COMMANDS,
    TENANT_COMMANDS_REPLIES,
)
from deps_template.domain.model import (
    CreateVersion,
    DefaultTemplateGroupCreated,
    DocumentTypeDeleted,
    ExtractorFieldDeleted,
    OrganisationCreated,
    TemplateGroupDeleted,
)
from deps_template.domain.model.commands import (
    GetTenantsReply,
    ImplementAutoMarkup,
    PerformTemplateExtraction,
)

logger = logging.getLogger(__name__)


def make_message_dispatcher(subscriber: IMessageConsumer, producer: IMessageProducer) -> IMessageConsumer:
    from deps_template.messaging.handlers import (  # noqa: WPS433
        create_version_handler,
        default_template_group_created_handler,
        document_type_deleted_handler,
        extractor_field_deleted,
        get_tenants_reply_handler,
        implement_auto_markup_handler,
        organisation_created_handler,
        perform_template_extraction_handler,
        template_group_deleted_handler,
    )

    commands_handlers = (
        CommandHandlersBuilder.from_channel(TEMPLATE_COMMANDS)
        .on_message(PerformTemplateExtraction, perform_template_extraction_handler)
        .on_message(CreateVersion, create_version_handler)
        .on_message(ImplementAutoMarkup, implement_auto_markup_handler)
        .and_from_channel(TENANT_COMMANDS_REPLIES)
        .on_message(GetTenantsReply, get_tenants_reply_handler)
        .for_queue(COMMANDS_QUEUE)
        .build()
    )

    events_handlers = (
        DomainEventHandlersBuilder.for_aggregate_type(GROUP_AGGREGATION)
        .on_event(TemplateGroupDeleted, template_group_deleted_handler)
        .on_event(DefaultTemplateGroupCreated, default_template_group_created_handler)
        .and_for_aggregate_type(DOCUMENTS_AGGREGATION)
        .on_event(OrganisationCreated, organisation_created_handler)
        .and_for_aggregate_type(EXTRACTOR_AGGREGATION)
        .on_event(ExtractorFieldDeleted, extractor_field_deleted)
        .and_for_aggregate_type(DOCUMENT_TYPE_EXCHANGER)
        .on_event(DocumentTypeDeleted, document_type_deleted_handler)
        .build()
    )

    cd = CommandDispatcher(commands_handlers, subscriber, producer)
    cd.initialize()

    ded = DomainEventDispatcher(events_handlers, subscriber)
    ded.initialize()

    logger.info("Start consuming...")

    return subscriber
