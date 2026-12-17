from dataclasses import dataclass

from opteranova.agent_boundary import ApplicationExtractionBoundary
from opteranova.assessments.service import AssessmentService
from opteranova.assessments.workflow import AssessmentWorkflow
from opteranova.ingestion.adapters.company_profile import CompanyProfileAdapter
from opteranova.ingestion.adapters.document import DocumentContentAdapter
from opteranova.ingestion.adapters.website import WebsiteContentAdapter
from opteranova.ingestion.service import SourceContentService
from opteranova.ingestion.workflow import IngestionWorkflow
from opteranova.knowledge_graph.service import KnowledgeGraphService
from opteranova.ontology.models import OntologyDefinition

from .factory import PostgresRepositories, create_postgres_repositories

@dataclass(frozen=True)
class PostgresApplication:
    repositories: PostgresRepositories
    assessment_service: AssessmentService
    assessment_workflow: AssessmentWorkflow
    ingestion_workflow: IngestionWorkflow
    knowledge_graph_service: KnowledgeGraphService
    extraction_boundary: ApplicationExtractionBoundary

def create_postgres_application(database_url: str, ontology: OntologyDefinition) -> PostgresApplication:
    repositories = create_postgres_repositories(database_url)
    assessment_service = AssessmentService(repositories.assessments)
    graph_service = KnowledgeGraphService(ontology, repositories.graphs)
    assessment_workflow = AssessmentWorkflow(assessment_service, graph_service)
    source_service = SourceContentService(repositories.sources)
    ingestion_workflow = IngestionWorkflow(
        source_service=source_service,
        assessment_repository=repositories.assessments,
        company_profile_adapter=CompanyProfileAdapter(),
        document_content_adapter=DocumentContentAdapter(),
        website_content_adapter=WebsiteContentAdapter(),
    )
    boundary = ApplicationExtractionBoundary(
        ontology=ontology,
        assessment_repository=repositories.assessments,
        source_repository=repositories.sources,
        evidence_repository=repositories.evidence,
        assertion_repository=repositories.assertions,
        graph_repository=repositories.graphs,
        knowledge_gap_repository=repositories.knowledge_gaps,
        transaction=repositories.unit_of_work.transaction,
    )
    return PostgresApplication(repositories, assessment_service, assessment_workflow, ingestion_workflow, graph_service, boundary)
