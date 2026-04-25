from collections import defaultdict
from uuid import uuid4

import pytest

from deps_template.domain.interfaces.repositories import (
    ITemplateRepository,
    IVersionRepository,
)
from deps_template.domain.model import (
    Coordinate,
    DataTypeCode,
    ExtractedMarkup,
    Markup,
    Template,
)
from deps_template.infrastructure.services.proxies import ExtractionProxy, FieldData
from deps_template.messaging.sagas_data import (
    AutoMarkupSagaData,
    AutoMarkupSteps,
    FieldMarkups,
)


def create_markup_from_extracted_markup(extracted_markup: ExtractedMarkup) -> dict[str, Markup]:
    expected_markups = defaultdict(list)
    for blob_name, markups in extracted_markup.items():
        for field_type, field_data in markups.items():
            for field_name, coords in field_data:
                expected_markups[blob_name].append(
                    Markup(
                        code=field_name,
                        type_=field_type,
                        coordinates=[Coordinate(*coords)],
                    )
                )
    return dict(expected_markups)


def _create_field_side_effect(*args, name: str, field_type: DataTypeCode, **kwargs) -> FieldData:
    return FieldData(id=uuid4().hex, name=name, type=field_type)


@pytest.mark.auto_markup_saga
def test_auto_markup_steps_add_fields(
    auto_markup_saga_steps: AutoMarkupSteps,
    test_template: Template,
    extracted_markup: ExtractedMarkup,
    fake_version_repository: IVersionRepository,
    fake_template_repository: ITemplateRepository,
    extraction_proxy_mock: ExtractionProxy,
):
    fake_template_repository.save(test_template)
    version = test_template.create_version(name="test-version")
    version.add_reference_pages(blob_names=list(extracted_markup.keys()))
    fake_version_repository.save(version)

    extraction_proxy_mock.create_extractor_field.side_effect = _create_field_side_effect

    sd = AutoMarkupSagaData(
        version_id=version.id(),
        template_id=version.template_id(),
        tenant_id=test_template.tenant_id(),
        extracted_markup=extracted_markup,
    )
    auto_markup_saga_steps.add_fields(sd)

    fields_dict = {field.name: field for field in sd.fields}
    field_markups: FieldMarkups = defaultdict(dict)

    for blob_name, markups in extracted_markup.items():
        for field_type, field_data in markups.items():
            for field_name, coords in field_data:
                field = fields_dict[field_name]
                assert field.id
                assert field.name == field_name
                assert field.type == field_type
                field_markups[blob_name][field.id] = [coords]

    assert sd.field_markups == field_markups


@pytest.mark.auto_markup_saga
def test_save_markups_save_markups(
    auto_markup_saga_steps: AutoMarkupSteps,
    test_template: Template,
    extracted_markup: ExtractedMarkup,
    fake_version_repository: IVersionRepository,
    fake_template_repository: ITemplateRepository,
    extraction_proxy_mock: ExtractionProxy,
):
    expected_markup = create_markup_from_extracted_markup(extracted_markup)
    fake_template_repository.save(test_template)
    version = test_template.create_version(name="test-version")
    version.add_reference_pages(blob_names=list(extracted_markup.keys()))
    fake_version_repository.save(version)

    extraction_proxy_mock.create_extractor_field.side_effect = _create_field_side_effect

    sd = AutoMarkupSagaData(
        version_id=version.id(),
        template_id=version.template_id(),
        tenant_id=test_template.tenant_id(),
        extracted_markup=extracted_markup,
    )
    auto_markup_saga_steps.add_fields(sd)
    auto_markup_saga_steps.save_markups(sd)
    version = fake_version_repository.version_of_id(sd.version_id, sd.template_id)

    fields = {field.id: field for field in sd.fields}

    for rp in version.reference_pages.values():
        markups = list(rp.markups.values())
        expected_markups = expected_markup[rp.blob_name]
        for markup, expected in zip(markups, expected_markups):
            assert markup.coordinates == expected.coordinates

            field = fields[markup.code]
            assert field.type == markup.type


@pytest.mark.auto_markup_saga
def test_add_field__duplicate_fields_saved(
    auto_markup_saga_steps: AutoMarkupSteps,
    test_template: Template,
    fake_version_repository: IVersionRepository,
    fake_template_repository: ITemplateRepository,
    extraction_proxy_mock: ExtractionProxy,
):
    field_name = "DUPLICATE"
    extracted_markup = {
        str(uuid4()): {
            DataTypeCode.STRING: [
                (field_name, [0.3, 0.4, 0.2, 0.5]),
            ],
        },
        str(uuid4()): {
            DataTypeCode.STRING: [
                (field_name, [-1.3, 0.4, 0.2, 0.5]),
            ],
        },
        str(uuid4()): {
            DataTypeCode.STRING: [
                (field_name, [0.3, 0.2, 0.4, 0.6]),
            ],
        },
    }
    fake_template_repository.save(test_template)
    version = test_template.create_version(name="test-version")
    version.add_reference_pages(blob_names=list(extracted_markup.keys()))
    fake_version_repository.save(version)

    extraction_proxy_mock.create_extractor_field.side_effect = _create_field_side_effect

    sd = AutoMarkupSagaData(
        version_id=version.id(),
        template_id=version.template_id(),
        tenant_id=test_template.tenant_id(),
        extracted_markup=extracted_markup,
    )
    auto_markup_saga_steps.add_fields(sd)

    assert all(field.name == field_name for field in sd.fields)


@pytest.mark.auto_markup_saga
def test_save_markups__no_fields_markup__no_errors(
    auto_markup_saga_steps: AutoMarkupSteps,
    test_template: Template,
    fake_version_repository: IVersionRepository,
    fake_template_repository: ITemplateRepository,
):
    fake_template_repository.save(test_template)
    version = test_template.create_version(name="test-version")
    fake_version_repository.save(version)

    sd = AutoMarkupSagaData(
        version_id=version.id(),
        template_id=version.template_id(),
        tenant_id=test_template.tenant_id(),
        field_markups=None,
    )

    try:
        auto_markup_saga_steps.save_markups(sd)
    except Exception:
        assert False, "save_markups failed with empty markups"


@pytest.mark.auto_markup_saga
def test_add_field__long_name_cut_to_max_length(
    auto_markup_saga_steps: AutoMarkupSteps,
    test_template: Template,
    fake_version_repository: IVersionRepository,
    fake_template_repository: ITemplateRepository,
    extraction_proxy_mock: ExtractionProxy,
):
    field_name = "a" * 230
    extracted_markup = {
        str(uuid4()): {
            DataTypeCode.STRING: [
                (field_name, [0.3, 0.4, 0.2, 0.5]),
            ],
        },
    }
    fake_template_repository.save(test_template)
    version = test_template.create_version(name="test-version")
    version.add_reference_pages(blob_names=list(extracted_markup.keys()))
    fake_version_repository.save(version)
    extraction_proxy_mock.create_extractor_field.side_effect = _create_field_side_effect

    sd = AutoMarkupSagaData(
        version_id=version.id(),
        template_id=version.template_id(),
        tenant_id=test_template.tenant_id(),
        extracted_markup=extracted_markup,
    )
    auto_markup_saga_steps.add_fields(sd)

    assert sd.fields[0].name == field_name[: auto_markup_saga_steps.MAX_FIELD_NAME_LENGTH]  # type: ignore
