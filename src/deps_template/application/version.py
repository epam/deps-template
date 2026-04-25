from typing import Optional, TypeVar

from deps_message_flow.commands.producer import CommandProducer
from deps_message_flow.events.common import DomainEvent
from deps_message_flow.events.publisher import DomainEventPublisher

from deps_template.domain.exceptions import TemplateNotFoundError
from deps_template.domain.interfaces.repositories import (
    ITemplateRepository,
    IVersionRepository,
)
from deps_template.domain.model import DataTypeCode, Version

__all__ = ["VersionService"]

DE = TypeVar("DE", bound=DomainEvent)
Coordinates = list[list[float]]
Markups = dict[str, Coordinates]
MarkupsTypes = dict[str, DataTypeCode]


class VersionService:
    AGGREGATE_TYPE: str = "Version"

    FILE_STORAGE_COMMANDS: str = "FileStorage"
    REPLY_CHANNEL: str = "VersionReplies"

    def __init__(
        self,
        version_repository: IVersionRepository,
        template_repository: ITemplateRepository,
        domain_event_publisher: DomainEventPublisher,
        command_producer: CommandProducer,
    ) -> None:
        self._version_repository = version_repository
        self._template_repository = template_repository
        self._domain_event_publisher = domain_event_publisher
        self._command_producer = command_producer

    def get_version(self, version_id: str, template_id: str, tenant_id: str) -> Version:
        self._check_template_existence(template_id=template_id, tenant_id=tenant_id)
        return self._version_repository.version_of_id(version_id=version_id, template_id=template_id)

    def create_version(
        self,
        template_id: str,
        tenant_id: str,
        name: str,
        original_blob_names: list[str],
        preprocessed_blob_names: list[str],
        *,
        description: Optional[str] = None,
    ) -> Version:
        template = self._template_repository.template_of_id(
            template_id=template_id,
            tenant_id=tenant_id,
        )

        version = template.create_version(name=name, description=description)
        version.add_original_files(blob_names=original_blob_names)
        version.add_reference_pages(blob_names=preprocessed_blob_names)

        self._version_repository.save(version=version)

        self._publish_events(version)

        return version

    def delete_version(
        self,
        version_id: str,
        template_id: str,
        tenant_id: str,
    ) -> None:
        self._check_template_existence(
            template_id=template_id,
            tenant_id=tenant_id,
        )
        version = self._version_repository.version_of_id(
            version_id=version_id,
            template_id=template_id,
        )
        self._version_repository.delete(version)

        self._publish_events(version)
        self._send_commands(version, self.FILE_STORAGE_COMMANDS)

    def delete_versions(self, template_id: str, tenant_id: str, version_ids: list[str]):
        self._check_template_existence(template_id=template_id, tenant_id=tenant_id)
        versions = self._version_repository.versions_of_ids(version_ids=version_ids, template_id=template_id)
        self._version_repository.delete_all(versions)

        for version in versions:
            self._publish_events(version)
            self._send_commands(version, self.FILE_STORAGE_COMMANDS)

    def rename_version(self, version_id: str, template_id: str, name: str) -> Version:
        version = self._version_repository.version_of_id(
            version_id=version_id,
            template_id=template_id,
        )
        version.rename(name)
        self._version_repository.save(version)
        return version

    def drop_versions(
        self,
        template_id: str,
        tenant_id: str,
    ) -> None:
        self._check_template_existence(
            template_id=template_id,
            tenant_id=tenant_id,
        )
        versions = self._version_repository.all_versions_of_template(
            template_id=template_id,
        )
        self._version_repository.delete_all(versions)

        for version in versions:
            self._publish_events(version)
            self._send_commands(version, self.FILE_STORAGE_COMMANDS)

    def save_markups(
        self,
        version_id: str,
        template_id: str,
        tenant_id: str,
        reference_page_id: str,
        markups: Markups,
        markup_types: MarkupsTypes,
    ) -> None:
        self._check_template_existence(
            template_id=template_id,
            tenant_id=tenant_id,
        )
        version = self._version_repository.version_of_id(
            version_id=version_id,
            template_id=template_id,
        )
        version.delete_reference_page_markups(reference_page_id)

        for markup, coordinates in markups.items():
            version.save_markup(
                reference_page_id=reference_page_id,
                code=markup,
                type_=markup_types[markup],
                coordinates=coordinates,
            )

        self._version_repository.save(version=version)

    def delete_markups(
        self,
        template_id: str,
        tenant_id: str,
        code: str,
    ) -> None:
        self._check_template_existence(template_id=template_id, tenant_id=tenant_id)
        template_versions = self._version_repository.all_versions_of_template(template_id=template_id)

        for template_version in template_versions:
            template_version.delete_markups(code=code)

        self._version_repository.save_all(template_versions)

    def _check_template_existence(
        self,
        template_id: str,
        tenant_id: str,
    ) -> None:
        if not self._template_repository.has_template(
            template_id=template_id,
            tenant_id=tenant_id,
        ):
            raise TemplateNotFoundError(template_id)

    def _publish_events(self, version: Version) -> None:
        self._domain_event_publisher.publish(
            self.AGGREGATE_TYPE,
            version.id(),
            version.events,
        )

    def _send_commands(self, version: Version, channel: str) -> None:
        for command in version.commands:
            self._command_producer.send(
                channel=channel,
                command=command,
                reply_to=self.REPLY_CHANNEL,
            )
