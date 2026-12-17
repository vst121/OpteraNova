
import pytest
from pydantic import ValidationError

from opteranova.ingestion.company_profile import CompanyProfile


def test_create_company_profile():
    profile = CompanyProfile(
        company_name="Caterpillar Energy Solutions",
        industry="Energy",
        company_size="Large",
        headquarters="Mannheim, Germany",
        description="Energy generation solutions.",
        products_and_services=["Gas engines", "CHP systems"],
        business_areas=["Manufacturing", "Engineering"],
        website_url="https://caterpillar-energy-solutions.de",
    )

    assert profile.company_name == "Caterpillar Energy Solutions"
    assert len(profile.products_and_services) == 2


def test_company_name_is_required():
    with pytest.raises(ValidationError):
        CompanyProfile()


def test_company_name_cannot_be_empty():
    with pytest.raises(ValidationError):
        CompanyProfile(company_name="")


def test_optional_fields_can_be_omitted():
    profile = CompanyProfile(company_name="Example GmbH")

    assert profile.industry is None
    assert profile.description is None
    assert profile.products_and_services == []
    assert profile.business_areas == []


def test_unknown_fields_are_rejected():
    with pytest.raises(ValidationError):
        CompanyProfile(
            company_name="Example GmbH",
            unknown_field="value",
        )


def test_company_name_cannot_contain_only_whitespace():
    with pytest.raises(ValidationError):
        CompanyProfile(company_name="   ")


def test_optional_text_fields_cannot_contain_only_whitespace():
    with pytest.raises(ValidationError):
        CompanyProfile(
            company_name="Example GmbH",
            industry="   ",
        )


def test_list_items_are_trimmed():
    profile = CompanyProfile(
        company_name="Example GmbH",
        products_and_services=["  Industrial equipment  "],
    )

    assert profile.products_and_services == ["Industrial equipment"]


def test_empty_list_items_are_rejected():
    with pytest.raises(ValidationError):
        CompanyProfile(
            company_name="Example GmbH",
            business_areas=["Manufacturing", "   "],
        )


def test_invalid_website_url_is_rejected():
    with pytest.raises(ValidationError):
        CompanyProfile(
            company_name="Example GmbH",
            website_url="not-a-valid-url",
        )
