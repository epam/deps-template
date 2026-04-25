from tests.factories import MatchedImageFactory


def test_extract_area(extraction_manager, template_image_content, empty_extracted_data):
    matched_image = MatchedImageFactory.from_bytes(content=template_image_content)

    extraction_manager.extract_areas(
        engine="TESSERACT",
        language="eng",
        matched_image=matched_image,
        extracted_data=empty_extracted_data,
    )
    assert empty_extracted_data.fields


def test_extract_area_with_empty_regions(extraction_manager, template_image_content, empty_extracted_data):
    matched_image = MatchedImageFactory.from_bytes(content=template_image_content, regions=[])

    extraction_manager.extract_areas(
        engine="TESSERACT",
        language="eng",
        matched_image=matched_image,
        extracted_data=empty_extracted_data,
    )
    assert not empty_extracted_data.fields
