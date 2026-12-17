from datetime import UTC, datetime

from opteranova.agent import EntityIdentityResolver
from opteranova.knowledge_graph.models import CompanyEntity

def entity(identifier: str, name: str, kind: str = "organization") -> CompanyEntity:
    now = datetime.now(UTC)
    return CompanyEntity(id=identifier, canonical_type=kind, name=name, created_at=now, updated_at=now)

def test_identity_resolver_matches_normalized_name_and_type():
    result = EntityIdentityResolver().resolve(entity("candidate", "Acme, GmbH"), [entity("existing", "ACME GmbH")])
    assert result.existing_id == "existing"
    assert result.confidence == 1.0

def test_identity_resolver_does_not_match_same_name_with_different_type():
    result = EntityIdentityResolver().resolve(entity("candidate", "Assembly", "business_process"), [entity("existing", "Assembly", "activity")])
    assert result.existing_id is None

def test_identity_resolver_marks_duplicate_matches_ambiguous():
    result = EntityIdentityResolver().resolve(entity("candidate", "Acme"), [entity("one", "Acme"), entity("two", "ACME")])
    assert result.existing_id is None
    assert result.reason == "ambiguous normalized name"
