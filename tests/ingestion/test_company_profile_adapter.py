
import json

from opteranova.ingestion.adapters.company_profile import (
    CompanyProfileAdapter,
)
from opteranova.ingestion.company_profile import CompanyProfile
from opteranova.ingestion.models import SourceType


def test_convert_company_profile_to_source_content():
    profile = CompanyProfile(
        company_name="Example GmbH",
        industry="Manufacturing",
        products_and_services=["Industrial equipment"],
    )

    adapter = CompanyProfileAdapter()

    source = adapter.convert(
        profile=profile,
        assessment_id="assessment_001",
    )

    assert source.assessment_id == "assessment_001"
    assert source.source_type == SourceType.COMPANY_PROFILE
    assert source.source_reference == "company-profile:Example GmbH"
    assert source.title == "Company Profile: Example GmbH"


def test_converted_content_contains_profile_data():
    profile = CompanyProfile(
        company_name="Example GmbH",
        industry="Manufacturing",
        business_areas=["Production", "Engineering"],
    )

    source = CompanyProfileAdapter().convert(
        profile=profile,
        assessment_id="assessment_001",
    )

    content = json.loads(source.content)

    assert content["company_name"] == "Example GmbH"
    assert content["industry"] == "Manufacturing"
    assert content["business_areas"] == ["Production", "Engineering"]


def test_converted_source_contains_metadata():
    profile = CompanyProfile(
        company_name="Example GmbH",
        industry="Manufacturing",
    )

    source = CompanyProfileAdapter().convert(
        profile=profile,
        assessment_id="assessment_001",
    )

    assert source.metadata["company_name"] == "Example GmbH"
    assert source.metadata["industry"] == "Manufacturing"


def test_each_conversion_generates_unique_source_id():
    profile = CompanyProfile(company_name="Example GmbH")
    adapter = CompanyProfileAdapter()

    first = adapter.convert(profile, "assessment_001")
    second = adapter.convert(profile, "assessment_001")

    assert first.id != second.id
