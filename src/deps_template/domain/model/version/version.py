import datetime as dt
from operator import attrgetter
from typing import Optional

from deps_template.domain.guards import Guard, ImmutableCheck, LengthCheck

from ..commands import DeleteFiles
from ..events import VersionDeleted
from ..shared import EntityId
from .coordinate import Coordinate
from .data_type_code import DataTypeCode
from .reference_page import ReferencePage

__all__ = ["Version"]


class Version:
    id = Guard[EntityId](EntityId, ImmutableCheck())
    template_id = Guard[EntityId](EntityId, ImmutableCheck())
    name = Guard[str](str)
    created_at = Guard[dt.datetime](dt.datetime, ImmutableCheck())
    original_files = Guard[list[str]](list)
    reference_pages = Guard[dict[str, ReferencePage]](dict)
    description = Guard[str](str, ImmutableCheck(), LengthCheck(max_length=100))

    def __init__(
        self,
        id_: EntityId,
        template_id: EntityId,
        name: str,
        *,
        created_at: Optional[dt.datetime] = None,
        original_files: Optional[list[str]] = None,
        reference_pages: Optional[list[ReferencePage]] = None,
        description: Optional[str] = None,
        events: Optional[list] = None,
    ) -> None:
        self.id = id_
        self.template_id = template_id
        self.name = name
        self.created_at = created_at or dt.datetime.now(dt.timezone.utc)
        self.original_files = original_files or []

        self.reference_pages = (
            {}
            if reference_pages is None
            else {
                reference_page.id(): reference_page
                for reference_page in sorted(reference_pages, key=attrgetter("order"))
            }
        )

        if description is not None:
            self.description = description

        self._commands: list = []
        self._events = events or []

        self._mark_out_fields: dict[str, str] = {}

    def __eq__(self, other: object) -> bool:
        return isinstance(other, self.__class__) and self.id == other.id

    @property
    def events(self) -> list:
        return self._events

    @property
    def commands(self) -> list:
        return self._commands

    def add_original_files(self, blob_names: list[str]) -> None:
        self.original_files.extend(blob_names)

    def add_reference_pages(self, blob_names: list[str]) -> None:
        for page, blob_name in enumerate(blob_names, start=1):
            reference_page_id = EntityId()
            self.reference_pages[reference_page_id()] = ReferencePage(reference_page_id, blob_name, page)

    def rename(self, name: str) -> None:
        self.name = name

    def save_markup(
        self,
        reference_page_id: str,
        code: str,
        type_: DataTypeCode,
        coordinates: list[list[float]],
    ) -> None:
        if self._is_field_marked_out(code) and not self._is_marked_out_for_page(
            code,
            reference_page_id,
        ):
            self._delete_marked_out_field(code)

        reference_page = self._find_reference_page(reference_page_id)
        reference_page.save_markup(code, type_, [Coordinate(*coordinate) for coordinate in coordinates])

        self._add_marked_out_field(code, reference_page_id)

    def delete_markups(self, code: str) -> None:
        reference_pages = self.reference_pages.values()

        for reference_page in reference_pages:
            reference_page.delete_markup(code=code)

    def delete(self) -> None:
        self._commands.append(
            DeleteFiles(
                file_paths=[reference_page.blob_name for reference_page in self.reference_pages.values()]
                + self.original_files
            )
        )
        self.reference_pages.clear()
        self._events.append(
            VersionDeleted(
                self.id(),
                self.template_id(),
            )
        )

    def delete_reference_page_markups(self, reference_page_id: str) -> None:
        reference_page = self._find_reference_page(reference_page_id)
        reference_page.delete_all_markups()

    def _find_reference_page(self, reference_page_id: str) -> ReferencePage:
        if (reference_page := self.reference_pages.get(reference_page_id)) is None:
            raise RuntimeError(f"[Version] Reference page {reference_page_id} not found.")

        return reference_page

    def _is_field_marked_out(self, code: str) -> bool:
        return code in self._mark_out_fields

    def _is_marked_out_for_page(self, code: str, reference_page_id: str) -> bool:
        return reference_page_id == self._mark_out_fields[code]

    def _add_marked_out_field(self, code: str, reference_page_id: str) -> None:
        self._mark_out_fields[code] = reference_page_id

    def _delete_marked_out_field(self, code: str) -> None:
        reference_page = self._find_reference_page(reference_page_id=self._mark_out_fields[code])
        reference_page.delete_markup(code)
        del self._mark_out_fields[code]
