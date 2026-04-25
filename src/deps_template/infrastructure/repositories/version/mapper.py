from datetime import datetime
from itertools import chain
from typing import Any

from deps_template.domain.model import (
    Coordinate,
    DataTypeCode,
    EntityId,
    Markup,
    ReferencePage,
    Version,
)


class VersionMapper:
    @staticmethod
    def to_dict(version: Version) -> dict[str, Any]:
        return {
            "version": {
                "template_id": version.template_id(),
                "id": version.id(),
                "name": version.name,
                "created_at": version.created_at,
                "original_files": version.original_files,
                "description": version.description,
            },
            "reference_pages": ReferencePageMapper.to_dict(version),
            "markups": MarkupMapper.to_dict(version.reference_pages),
        }

    @staticmethod
    def to_dicts(versions: list[Version]) -> dict[str, Any]:
        return {
            "versions": [
                {
                    "template_id": version.template_id(),
                    "id": version.id(),
                    "name": version.name,
                    "created_at": version.created_at,
                    "original_files": version.original_files,
                    "description": version.description,
                }
                for version in versions
            ],
            "reference_pages": list(
                chain.from_iterable([ReferencePageMapper.to_dict(version) for version in versions])
            ),
            "markups": list(
                chain.from_iterable([MarkupMapper.to_dict(version.reference_pages) for version in versions])
            ),
        }

    @staticmethod
    def from_dict(raw_version: dict[str, Any]) -> Version:
        return Version(
            id_=EntityId(raw_version["id"]),
            template_id=EntityId(raw_version["template_id"]),
            name=raw_version["name"],
            created_at=datetime.strptime(raw_version["created_at"], "%Y-%m-%dT%H:%M:%S.%f"),
            original_files=raw_version["original_files"],
            reference_pages=[ReferencePageMapper.from_dict(page) for page in raw_version["reference_pages"]],
            description=raw_version["description"],
        )


class ReferencePageMapper:
    @staticmethod
    def to_dict(version: Version) -> list[dict[str, Any]]:
        pages = []
        for reference_pages_id, page in version.reference_pages.items():
            pages.append(
                {
                    "version_id": version.id(),
                    "id": reference_pages_id,
                    "blob_name": page.blob_name,
                    "order": page.order,
                }
            )

        return pages

    @staticmethod
    def from_dict(raw_page: dict[str, Any]) -> ReferencePage:
        if any(raw_page["markups"]):
            return ReferencePage(
                id_=EntityId(raw_page["id"]),
                blob_name=raw_page["blob_name"],
                order=raw_page["order"],
                markups=[MarkupMapper.from_dict(markup) for markup in raw_page["markups"]],
            )
        return ReferencePage(
            id_=EntityId(raw_page["id"]),
            blob_name=raw_page["blob_name"],
            order=raw_page["order"],
        )


class MarkupMapper:
    @staticmethod
    def to_dict(pages: dict[str, Any]) -> list[dict[str, Any]]:
        markups = []
        for reference_page_id, page in pages.items():
            for field_code, markup in page.markups.items():
                markups.append(
                    {
                        "reference_page_id": reference_page_id,
                        "code": field_code,
                        "type": markup.type.value,
                        "coordinates": [CoordinateMapper.to_dict(coordinate) for coordinate in markup.coordinates],
                    }
                )

        return markups

    @staticmethod
    def from_dict(raw_markup: dict[str, Any]) -> Markup:
        return Markup(
            code=raw_markup["code"],
            type_=DataTypeCode(raw_markup["type"]),
            coordinates=[CoordinateMapper.from_dict(coordinate) for coordinate in raw_markup["coordinates"]],
        )


class CoordinateMapper:
    @staticmethod
    def to_dict(coordinate: Coordinate) -> dict[str, float]:
        return {"x": coordinate.x, "y": coordinate.y, "w": coordinate.w, "h": coordinate.h}

    @staticmethod
    def from_dict(raw_coordinate: dict[str, float]) -> Coordinate:
        return Coordinate(
            x=raw_coordinate["x"],
            y=raw_coordinate["y"],
            w=raw_coordinate["w"],
            h=raw_coordinate["h"],
        )
