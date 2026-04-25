import contextlib
import logging

from dependency_injector.wiring import Provide, inject
from deps_message_flow.commands.common import (
    CommandMessageHeaders,
    make_message_for_command,
)
from deps_message_flow.commands.consumer import (
    CommandHandlerReplyBuilder,
    CommandMessage,
)
from deps_message_flow.events.mappers import JsonMapper
from deps_message_flow.events.subscriber.domain_event_envelope import (
    DomainEventEnvelope,
)
from deps_message_flow.messaging.common import IMessage

from deps_template.api.auth import get_current_user_tenant
from deps_template.application import (
    AutoMarkupService,
    GroupService,
    TemplateExtractor,
    TemplateService,
    VersionService,
)
from deps_template.containers import Containers
from deps_template.domain.exceptions import BusinessException, TemplateNotFoundError
from deps_template.domain.model import (
    TEMPLATE_EXTRACTOR_CODE,
    AutoMarkupFailedReply,
    CreateVersionReply,
    DefaultTemplateGroupCreated,
    DocumentTypeDeleted,
    ExtractorFieldDeleted,
    OrganisationCreated,
    TemplateGroupDeleted,
)
from deps_template.domain.model.commands import PerformExtractionStepReply
from deps_template.infrastructure.services.proxies import ExtractionProxy
from deps_template.messaging.reply_builder import ReplyBuilder

from .error_type import ErrorType

logger = logging.getLogger(__name__)

__all__ = [
    "perform_template_extraction_handler",
    "create_version_handler",
    "template_group_deleted_handler",
    "organisation_created_handler",
    "default_template_group_created_handler",
    "get_tenants_reply_handler",
    "implement_auto_markup_handler",
    "extractor_field_deleted",
    "document_type_deleted_handler",
]

REPLY_TO_MOCK = "NONE"


@inject
def perform_template_extraction_handler(
    command_message: CommandMessage,
    extractor_service: TemplateExtractor = Provide[Containers.application.extractor],
    extraction: ExtractionProxy = Provide[Containers.external_services.extraction_proxy],
) -> list[IMessage]:
    replies_channel = command_message.message.headers[CommandMessageHeaders.REPLY_TO]
    document_id = command_message.command.document_id
    template_id = command_message.command.template_id
    version_id = command_message.command.version_id
    engine = command_message.command.engine
    language = command_message.command.language
    error_type = None
    error_message = None

    try:
        extracted_data = extractor_service.evaluate(
            document_id=document_id, template_id=template_id, version_id=version_id, engine=engine, language=language
        )
        extraction.save_extracted_data(document_id, extracted_data)
    except BusinessException as e:
        error_type, error_message = ErrorType.BUSINESS, str(e)
    except Exception as e:
        error_type, error_message = ErrorType.SYSTEM, str(e)

    if error_type is not None:
        logger.error("Failed to perform extraction!\nReason: %s" % error_message)

    command_reply = PerformExtractionStepReply(error_type, error_message)
    message_reply = make_message_for_command(
        channel=replies_channel,
        payload=JsonMapper().serialize(command_reply),
        command_type=command_reply.__class__.__name__,
        reply_to=REPLY_TO_MOCK,
    )

    return [CommandHandlerReplyBuilder.with_success(message_reply)]


@inject
def create_version_handler(
    command_message: CommandMessage,
    version_service: VersionService = Provide[Containers.application.version],
) -> list[IMessage]:
    name = command_message.command.name
    template_id = command_message.command.template_id

    try:
        version = version_service.create_version(
            template_id=template_id,
            tenant_id=command_message.command.tenant_id,
            name=name,
            original_blob_names=command_message.command.original_blob_names,
            preprocessed_blob_names=command_message.command.preprocessed_blob_names,
            description=command_message.command.description,
        )

        logger.info(
            "Version with name '%s' and id '%s' for template with id '%s' created" % (name, version.id(), template_id)
        )

        return [
            ReplyBuilder.with_success(
                CreateVersionReply(template_id=template_id, name=name, version_id=version.id()),
            )
        ]

    except Exception as e:
        logger.info("Version with name '%s' for template with id '%s' failed. Reason: %s" % (name, template_id, e))

        return [ReplyBuilder.with_failure(CreateVersionReply(template_id=template_id, name=name))]


@inject
def get_tenants_reply_handler(
    command_message: CommandMessage,
    group_service: GroupService = Provide[Containers.application.group],
) -> None:
    for tenant in command_message.command.tenant_ids:
        if group_service.find_default_group_of_tenant(tenant) is None:
            group_service.create_default_group(tenant)


@inject
def default_template_group_created_handler(
    dee: DomainEventEnvelope[DefaultTemplateGroupCreated],
    group_service: GroupService = Provide[Containers.application.group],
) -> None:
    group_service.add_templates_to_default_group(
        tenant_id=dee.event.tenant_id,
    )


@inject
def template_group_deleted_handler(
    dee: DomainEventEnvelope[TemplateGroupDeleted],
    group_service: GroupService = Provide[Containers.application.group],
) -> None:
    try:
        group_service.add_templates_to_default_group(dee.event.tenant_id)
    except Exception:
        logger.error("template_group_deleted_handler failed", exc_info=True)


@inject
def organisation_created_handler(
    dee: DomainEventEnvelope[OrganisationCreated],
    group_service: GroupService = Provide[Containers.application.group],
) -> None:
    group_service.create_default_group(dee.event.id)


@inject
def implement_auto_markup_handler(
    command_message: CommandMessage,
    auto_markup_service: AutoMarkupService = Provide[Containers.application.auto_markup],
) -> list[IMessage]:
    template_id = command_message.command.template_id
    version_id = command_message.command.version_id
    tenant_id = command_message.command.tenant_id

    try:
        auto_markup_service.implement_auto_markup(template_id, version_id, tenant_id)
        return [ReplyBuilder.with_success()]
    except Exception as e:
        logger.error("Auto markup failed: %s", e, exc_info=True)
        return [ReplyBuilder.with_failure(AutoMarkupFailedReply())]


@inject
def extractor_field_deleted(
    dee: DomainEventEnvelope[ExtractorFieldDeleted],
    version_service: VersionService = Provide[Containers.application.version],
) -> None:
    if dee.event.extractor_type != TEMPLATE_EXTRACTOR_CODE:
        return

    tenant_id = get_current_user_tenant()

    try:
        version_service.delete_markups(
            tenant_id=tenant_id,
            template_id=dee.event.document_type_code,
            code=dee.event.code,
        )
    except TemplateNotFoundError:
        logger.warning(
            f"Couldn't delete markups for Template `{dee.event.document_type_code}`, Template not found.",
        )


@inject
def document_type_deleted_handler(
    dee: DomainEventEnvelope[DocumentTypeDeleted],
    template_service: TemplateService = Provide[Containers.application.template],
) -> None:
    with contextlib.suppress(TemplateNotFoundError):
        template_service.delete_template(
            template_id=dee.event.document_type,
            tenant_id=dee.event.tenant,
        )
