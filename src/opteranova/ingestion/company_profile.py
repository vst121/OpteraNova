from pydantic import Field, HttpUrl, field_validator

from opteranova.ontology.models import StrictModel


class CompanyProfile(StrictModel):
    company_name: str = Field(min_length=1)
    industry: str | None = None
    company_size: str | None = None
    headquarters: str | None = None
    description: str | None = None
    products_and_services: list[str] = Field(default_factory=list)
    business_areas: list[str] = Field(default_factory=list)
    website_url: HttpUrl | None = None

    @field_validator(
        "company_name",
        "industry",
        "company_size",
        "headquarters",
        "description",
    )
    @classmethod
    def validate_text_fields(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Text fields cannot contain only whitespace.")
        return value.strip() if value is not None else None

    @field_validator("products_and_services", "business_areas")
    @classmethod
    def validate_list_items(cls, values: list[str]) -> list[str]:
        cleaned = [value.strip() for value in values]

        if any(not value for value in cleaned):
            raise ValueError("List items cannot be empty.")

        return cleaned
