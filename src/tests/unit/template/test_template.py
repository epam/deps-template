from deps_extracted_data.serializers.v1.field_data import SerializedGenericData


def test_template(template, document_info, template_id, version_id):
    document_id = document_info[0]

    edata = template.evaluate(document_id, template_id, version_id)
    edata_fields = edata.fields
    edata_fields.sort(key=lambda field: field.field_code)
    fields_list = [
        {
            "fieldPk": field.field_code,
            "data": SerializedGenericData.from_model(field.data).dict(exclude={"source_bbox_coordinates"}),
        }
        for field in edata_fields
    ]

    assert len(fields_list) == 10
    for field in edata_fields:
        assert field.data
