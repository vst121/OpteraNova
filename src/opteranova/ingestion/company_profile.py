
from pydantic import Field

from opteranova.ontology.models import StrictModel


class CompanyProfile(StrictModel):
    company_name: str = Field(min_length=1)
    industry: str | None = None
    company_size: str | None = None
    headquarters: str | None = None
    description: str | None = None
    products_and_services: list[str] = Field(default_factory=list)
    business_areas: list[str] = Field(default_factory=list)
    website_url: str | None = None
