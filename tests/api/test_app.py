from fastapi.testclient import TestClient

from opteranova.api.app import create_app
from opteranova.assertions.repositories.memory import InMemoryAssertionRepository
from opteranova.assessments.repositories.memory import InMemoryAssessmentRepository
from opteranova.knowledge_graph.repositories.memory import InMemoryKnowledgeGraphRepository
from opteranova.knowledge_gaps.repositories.memory import InMemoryKnowledgeGapRepository
from opteranova.ontology.models import Assertion, AssertionObject, KnowledgeGap
from opteranova.ontology.models import PredicateType
from opteranova.knowledge_graph.models import CompanyEntity, CompanyKnowledgeGraph
from datetime import UTC, datetime


def test_create_and_get_assessment() -> None:
    client = TestClient(create_app())

    created = client.post(
        "/assessments",
        json={"organization_entity_id": "org_example"},
    )

    assert created.status_code == 201
    payload = created.json()
    assert payload["organization_entity_id"] == "org_example"
    assert payload["status"] == "draft"

    fetched = client.get(f"/assessments/{payload['id']}")
    assert fetched.status_code == 200
    assert fetched.json() == payload


def test_sources_can_be_ingested_and_listed_for_active_assessment() -> None:
    client = TestClient(create_app())
    created = client.post("/assessments", json={"organization_entity_id": "org_sources"}).json()
    client.post(f"/assessments/{created['id']}/start")

    response = client.post(
        f"/assessments/{created['id']}/sources/company-profile",
        json={"company_name": "Example GmbH", "industry": "Manufacturing"},
    )

    assert response.status_code == 201
    assert response.json()["source_type"] == "company_profile"
    listed = client.get(f"/assessments/{created['id']}/sources")
    assert len(listed.json()) == 1
    detail = client.get(f"/assessments/{created['id']}/sources/{response.json()['id']}")
    assert detail.status_code == 200
    assert "Example GmbH" in detail.json()["content"]


def test_website_and_document_sources_are_supported() -> None:
    client = TestClient(create_app())
    created = client.post("/assessments", json={"organization_entity_id": "org_multi_source"}).json()
    client.post(f"/assessments/{created['id']}/start")

    website = client.post(
        f"/assessments/{created['id']}/sources/website",
        json={"website_url": "https://example.com", "content": "Example company content", "title": "Example"},
    )
    document = client.post(
        f"/assessments/{created['id']}/sources/document",
        json={"filename": "brief.txt", "content": "Business brief", "media_type": "text/plain"},
    )

    assert website.status_code == 201
    assert website.json()["source_type"] == "website"
    assert document.status_code == 201
    assert document.json()["source_type"] == "document"


def test_sources_cannot_be_added_to_a_draft_assessment() -> None:
    client = TestClient(create_app())
    created = client.post("/assessments", json={"organization_entity_id": "org_draft_source"}).json()

    response = client.post(
        f"/assessments/{created['id']}/sources/document",
        json={"filename": "brief.txt", "content": "Business brief"},
    )

    assert response.status_code == 409


def test_sources_cannot_be_added_after_completion() -> None:
    client = TestClient(create_app())
    created = client.post("/assessments", json={"organization_entity_id": "org_completed_source"}).json()
    client.post(f"/assessments/{created['id']}/start")
    client.post(f"/assessments/{created['id']}/complete")

    response = client.post(
        f"/assessments/{created['id']}/sources/document",
        json={"filename": "later.txt", "content": "Late content"},
    )

    assert response.status_code == 409


def test_sources_for_missing_assessment_return_404() -> None:
    client = TestClient(create_app())

    response = client.get("/assessments/assessment_missing/sources")

    assert response.status_code == 404


def test_source_cannot_be_read_through_another_assessment() -> None:
    client = TestClient(create_app())
    first = client.post("/assessments", json={"organization_entity_id": "org_first"}).json()
    second = client.post("/assessments", json={"organization_entity_id": "org_second"}).json()
    client.post(f"/assessments/{first['id']}/start")
    source = client.post(
        f"/assessments/{first['id']}/sources/document",
        json={"filename": "private.txt", "content": "Private source"},
    ).json()

    response = client.get(f"/assessments/{second['id']}/sources/{source['id']}")

    assert response.status_code == 404


def test_knowledge_gaps_can_be_reviewed_and_updated() -> None:
    gaps = InMemoryKnowledgeGapRepository()
    client = TestClient(create_app(knowledge_gap_repository=gaps))
    created = client.post("/assessments", json={"organization_entity_id": "org_gaps"}).json()
    gap = KnowledgeGap(
        id="gap_review",
        question="Which process causes delays?",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    gaps.save(created["id"], gap)

    listed = client.get(f"/assessments/{created['id']}/knowledge-gaps")
    updated = client.patch(
        f"/assessments/{created['id']}/knowledge-gaps/{gap.id}",
        json={"status": "resolved"},
    )

    assert listed.status_code == 200
    assert listed.json()[0]["id"] == gap.id
    assert updated.status_code == 200
    assert updated.json()["status"] == "resolved"


def test_resolving_gap_removes_its_opportunity() -> None:
    gaps = InMemoryKnowledgeGapRepository()
    client = TestClient(create_app(knowledge_gap_repository=gaps))
    created = client.post("/assessments", json={"organization_entity_id": "org_gap_lifecycle"}).json()
    gap = KnowledgeGap(
        id="gap_lifecycle",
        question="How is work prioritized?",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    gaps.save(created["id"], gap)

    before = client.get(f"/assessments/{created['id']}/opportunities")
    client.patch(
        f"/assessments/{created['id']}/knowledge-gaps/{gap.id}",
        json={"status": "resolved"},
    )
    after = client.get(f"/assessments/{created['id']}/opportunities")

    assert len(before.json()) == 1
    assert after.json() == []


def test_deferring_gap_keeps_its_opportunity_for_review() -> None:
    gaps = InMemoryKnowledgeGapRepository()
    client = TestClient(create_app(knowledge_gap_repository=gaps))
    created = client.post("/assessments", json={"organization_entity_id": "org_gap_deferred"}).json()
    gap = KnowledgeGap(
        id="gap_deferred",
        question="Which capability needs more evidence?",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    gaps.save(created["id"], gap)

    client.patch(
        f"/assessments/{created['id']}/knowledge-gaps/{gap.id}",
        json={"status": "deferred"},
    )
    response = client.get(f"/assessments/{created['id']}/opportunities")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_review_endpoints_expose_assertions_and_evidence() -> None:
    client = TestClient(create_app())
    created = client.post("/assessments", json={"organization_entity_id": "org_review"}).json()

    assertions = client.get(f"/assessments/{created['id']}/assertions")
    evidence = client.get(f"/assessments/{created['id']}/evidence")

    assert assertions.status_code == 200
    assert evidence.status_code == 200
    assert assertions.json() == []
    assert evidence.json() == []


def test_entity_can_be_approved_for_human_review() -> None:
    graphs = InMemoryKnowledgeGraphRepository()
    client = TestClient(create_app(graph_repository=graphs))
    created = client.post("/assessments", json={"organization_entity_id": "org_entity_review"}).json()
    graph = graphs.get_by_assessment_id(created["id"])
    graph = graph.model_copy(update={
        "entities": [CompanyEntity(
            id="entity_review",
            canonical_type="organization",
            name="Example GmbH",
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
        )]
    })
    graphs.save(graph)

    response = client.patch(
        f"/assessments/{created['id']}/entities/entity_review/review",
        json={"status": "approved", "reviewed_by": "manager@example.com"},
    )

    assert response.status_code == 200
    assert response.json()["entities"][0]["review_status"] == "approved"


def test_assertion_can_be_rejected_for_human_review() -> None:
    assertions_repo = InMemoryAssertionRepository()
    client = TestClient(create_app(assertion_repository=assertions_repo))
    created = client.post("/assessments", json={"organization_entity_id": "org_assertion_review"}).json()
    assertion = Assertion(
        id="assertion_review",
        subject_id="entity_1",
        subject_type="organization",
        predicate="has_name",
        predicate_type=PredicateType.ATTRIBUTE,
        object=AssertionObject(type="string", value="Example GmbH"),
        epistemic_status="inferred",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    assertions_repo.save(created["id"], assertion)

    response = client.patch(
        f"/assessments/{created['id']}/assertions/{assertion.id}/review",
        json={"status": "rejected", "reviewed_by": "manager@example.com"},
    )

    assert response.status_code == 200
    assert response.json()["review_status"] == "rejected"
    assert response.json()["reviewed_by"] == "manager@example.com"


def test_knowledge_graph_is_available_for_review() -> None:
    client = TestClient(create_app())
    created = client.post("/assessments", json={"organization_entity_id": "org_graph_review"}).json()

    response = client.get(f"/assessments/{created['id']}/knowledge-graph")

    assert response.status_code == 200
    assert response.json()["assessment_id"] == created["id"]


def test_text_document_upload_is_extracted_and_stored() -> None:
    client = TestClient(create_app())
    created = client.post("/assessments", json={"organization_entity_id": "org_upload"}).json()
    client.post(f"/assessments/{created['id']}/start")

    response = client.post(
        f"/assessments/{created['id']}/sources/document/upload",
        files={"file": ("brief.txt", b"Uploaded business brief", "text/plain")},
    )

    assert response.status_code == 201
    assert response.json()["source_type"] == "document"
    detail = client.get(f"/assessments/{created['id']}/sources/{response.json()['id']}")
    assert detail.json()["content"] == "Uploaded business brief"


def test_health_endpoint() -> None:
    response = TestClient(create_app()).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_endpoint_reports_local_storage_mode() -> None:
    response = TestClient(create_app()).get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "storage": "memory"}


def test_minimal_ui_is_available() -> None:
    response = TestClient(create_app()).get("/ui")

    assert response.status_code == 200
    assert "OpteraNova" in response.text


def test_mvp_end_to_end_workflow() -> None:
    gaps = InMemoryKnowledgeGapRepository()
    client = TestClient(create_app(knowledge_gap_repository=gaps))

    created = client.post("/assessments", json={"organization_entity_id": "org_e2e"}).json()
    assessment_id = created["id"]
    assert created["status"] == "draft"

    assert client.post(f"/assessments/{assessment_id}/start").json()["status"] == "in_progress"
    source = client.post(
        f"/assessments/{assessment_id}/sources/company-profile",
        json={"company_name": "Example GmbH", "industry": "Manufacturing"},
    )
    assert source.status_code == 201

    gaps.save(assessment_id, KnowledgeGap(
        id="gap_e2e",
        question="How are production orders coordinated?",
        priority="high",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    ))
    assert len(client.get(f"/assessments/{assessment_id}/knowledge-gaps").json()) == 1
    assert len(client.get(f"/assessments/{assessment_id}/opportunities").json()) == 1
    assert len(client.get(f"/assessments/{assessment_id}/transformation-proposals").json()) == 1
    assert client.post(f"/assessments/{assessment_id}/complete").json()["status"] == "completed"


def test_list_assessments_returns_created_items() -> None:
    client = TestClient(create_app())
    first = client.post("/assessments", json={"organization_entity_id": "org_one"}).json()
    second = client.post("/assessments", json={"organization_entity_id": "org_two"}).json()

    response = client.get("/assessments")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [first["id"], second["id"]]


def test_list_assessments_can_filter_by_status() -> None:
    client = TestClient(create_app())
    draft = client.post("/assessments", json={"organization_entity_id": "org_draft"}).json()
    active = client.post("/assessments", json={"organization_entity_id": "org_active"}).json()
    client.post(f"/assessments/{active['id']}/start")

    response = client.get("/assessments", params={"status": "in_progress"})

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [active["id"]]
    assert draft["id"] != active["id"]


def test_get_missing_assessment_returns_404() -> None:
    client = TestClient(create_app())

    response = client.get("/assessments/assessment_missing")

    assert response.status_code == 404


def test_review_missing_assessment_returns_404() -> None:
    response = TestClient(create_app()).get("/assessments/assessment_missing/review")

    assert response.status_code == 404


def test_opportunities_endpoint_returns_candidates_for_assessment() -> None:
    client = TestClient(create_app())
    created = client.post("/assessments", json={"organization_entity_id": "org_opportunities"}).json()

    response = client.get(f"/assessments/{created['id']}/opportunities")

    assert response.status_code == 200
    assert response.json() == []


def test_opportunities_endpoint_returns_open_gap_candidate() -> None:
    gaps = InMemoryKnowledgeGapRepository()
    client = TestClient(create_app(knowledge_gap_repository=gaps))
    created = client.post("/assessments", json={"organization_entity_id": "org_gap"}).json()
    gaps.save(created["id"], KnowledgeGap(
        id="gap_api",
        question="How are customer requests handled?",
        priority="high",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    ))

    response = client.get(f"/assessments/{created['id']}/opportunities")

    assert response.status_code == 200
    assert response.json()[0]["source_gap_id"] == "gap_api"
    assert response.json()[0]["priority"] == "high"


def test_opportunities_endpoint_excludes_resolved_gaps() -> None:
    gaps = InMemoryKnowledgeGapRepository()
    client = TestClient(create_app(knowledge_gap_repository=gaps))
    created = client.post("/assessments", json={"organization_entity_id": "org_resolved"}).json()
    gaps.save(created["id"], KnowledgeGap(
        id="gap_closed_api",
        question="What was already resolved?",
        status="resolved",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    ))

    response = client.get(f"/assessments/{created['id']}/opportunities")

    assert response.status_code == 200
    assert response.json() == []


def test_transformation_proposals_endpoint_returns_drafts() -> None:
    gaps = InMemoryKnowledgeGapRepository()
    client = TestClient(create_app(knowledge_gap_repository=gaps))
    created = client.post("/assessments", json={"organization_entity_id": "org_proposals"}).json()
    gaps.save(created["id"], KnowledgeGap(
        id="gap_proposal",
        question="How are requests coordinated?",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    ))

    response = client.get(f"/assessments/{created['id']}/transformation-proposals")

    assert response.status_code == 200
    assert response.json()[0]["status"] == "draft_for_review"


def test_transformation_proposals_missing_assessment_returns_404() -> None:
    response = TestClient(create_app()).get(
        "/assessments/assessment_missing/transformation-proposals"
    )

    assert response.status_code == 404


def test_app_accepts_injected_repositories() -> None:
    client = TestClient(create_app(InMemoryAssessmentRepository(), InMemoryKnowledgeGraphRepository()))

    response = client.post("/assessments", json={"organization_entity_id": "org_injected"})

    assert response.status_code == 201


def test_postgres_app_factory_is_available() -> None:
    from opteranova.api.app import create_postgres_app

    assert callable(create_postgres_app)


def test_configured_app_defaults_to_local_mvp() -> None:
    from opteranova.api.app import create_configured_app

    client = TestClient(create_configured_app(database_url=""))
    assert client.get("/assessments").status_code == 200


def test_assessment_review_and_lifecycle() -> None:
    client = TestClient(create_app())
    created = client.post(
        "/assessments",
        json={"organization_entity_id": "org_demo"},
    ).json()

    review = client.get(f"/assessments/{created['id']}/review")
    assert review.status_code == 200
    assert review.json()["graph_id"]
    assert review.json()["entity_count"] == 0
    assert review.json()["opportunity_count"] == 0
    assert review.json()["transformation_proposal_count"] == 0

    started = client.post(f"/assessments/{created['id']}/start")
    assert started.status_code == 200
    assert started.json()["status"] == "in_progress"

    completed = client.post(f"/assessments/{created['id']}/complete")
    assert completed.status_code == 200
    assert completed.json()["status"] == "completed"


def test_lifecycle_rejects_missing_assessment_and_invalid_transition() -> None:
    client = TestClient(create_app())

    missing = client.post("/assessments/assessment_missing/start")
    assert missing.status_code == 404

    created = client.post(
        "/assessments",
        json={"organization_entity_id": "org_demo"},
    ).json()

    invalid = client.post(f"/assessments/{created['id']}/complete")
    assert invalid.status_code == 409
