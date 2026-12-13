# OpteraNova — MVP Technical Architecture

**Version:** 0.1  
**Status:** Initial Architecture Proposal

## 1. Purpose

This document defines the initial technical architecture of OpteraNova MVP.

It translates the product vision and Business Ontology into an implementable software architecture.

The architecture must support evidence-based business understanding, document intelligence, structured knowledge extraction, and future AI-assisted business transformation.

## 2. Architectural Principles

- **Business-first:** Understand the organization before proposing solutions.
- **Evidence-driven:** Every meaningful business claim must be traceable to its source.
- **Ontology-aligned:** Business knowledge must follow the canonical ontology.
- **Application-owned control:** The application manages state, permissions, workflow, and persistence.
- **AI-assisted intelligence:** AI components interpret, extract, classify, and synthesize information.
- **Human oversight:** Important findings and recommendations remain reviewable.
- **Incremental development:** Start with a small, working MVP and extend it progressively.
- **Model independence:** Avoid coupling business logic to a specific LLM provider.

## 3. MVP Scope

### Initial capabilities

1. Company Website Discovery
2. Business Document Intelligence
3. Evidence Extraction and Management
4. Initial Business Knowledge Model
5. Ontology-based validation

### Planned extensions

- Business Process Discovery
- Opportunity Discovery
- Opportunity Evaluation
- Transformation Initiative Design
- Continuous Improvement

These extensions are architectural targets, not requirements for the first implementation.

## 4. High-Level Architecture

The system consists of the following logical components:

### 4.1 Application Layer

Responsible for:

- User interaction
- Company and assessment management
- Workflow orchestration
- Review and approval
- API endpoints

### 4.2 Discovery Layer

Responsible for collecting business information from:

- Public company websites
- Uploaded documents
- Structured company profiles

### 4.3 Document Intelligence Layer

Responsible for:

- Document parsing
- Text extraction
- Content segmentation
- Metadata extraction
- Source location preservation

### 4.4 AI Intelligence Layer

Responsible for:

- Business information extraction
- Entity and relationship identification
- Classification against ontology concepts
- Assertion generation
- Evidence-based synthesis

### 4.5 Knowledge Layer

Responsible for:

- Canonical ontology loading
- Company-specific entities
- Assertions and relationships
- Evidence references
- Knowledge validation

### 4.6 Persistence Layer

Responsible for storing:

- Organizations and assessments
- Source documents and metadata
- Extracted content
- Entities and relationships
- Assertions and evidence

## 5. Initial Information Flow

1. A user creates a company assessment.
2. The user provides a company website or uploads documents.
3. The discovery component collects the available information.
4. The document intelligence component extracts and segments the content.
5. AI components identify business concepts and candidate relationships.
6. The ontology layer validates the extracted concepts.
7. Assertions are linked to their supporting evidence.
8. The application stores the resulting company knowledge.
9. The user reviews the extracted information and its evidence.

## 6. AI and Application Responsibilities

The application owns:

- Workflow state
- Assessment lifecycle
- Data validation
- Persistence
- Access control
- Review and approval

AI components own:

- Semantic interpretation
- Information extraction
- Entity resolution suggestions
- Relationship identification
- Business information synthesis

AI-generated results must be treated as candidate knowledge until validated.

## 7. Evidence and Trust

Each assertion should preserve:

- Subject
- Predicate
- Object or value
- Epistemic status
- Supporting evidence references
- Optional confidence
- Assessment context

Evidence should preserve:

- Source identifier
- Source type
- Document or URL reference
- Page or text location
- Extracted passage
- Retrieval timestamp

Contradictory evidence must not be silently discarded.

## 8. Initial Technology Direction

The following is a proposed starting point, not an irreversible technology commitment:

- **Backend:** Python and FastAPI
- **Data validation:** Pydantic
- **Ontology definitions:** YAML
- **Database:** PostgreSQL
- **Document storage:** Local storage during development, with an object-storage abstraction
- **AI integration:** Provider-independent LLM interface
- **Frontend:** To be defined separately
- **Testing:** Pytest

A graph database is not required for the initial MVP. The knowledge layer should expose a repository abstraction so that graph-oriented persistence can be introduced when justified.

## 9. Initial Development Boundaries

The first implementation should demonstrate:

- Creating a company assessment
- Analyzing a public website
- Uploading and reading business documents
- Extracting structured business information
- Mapping extracted information to ontology concepts
- Preserving evidence and source locations
- Validating structured outputs
- Reviewing extracted knowledge

It should not attempt autonomous process changes, production system integrations, or fully automated transformation execution.

## 10. Architecture Success Criteria

The architecture is successful when:

- Website and document sources can be processed through a consistent workflow.
- Extracted information can be represented using the Business Ontology.
- Claims can be traced to their sources.
- AI outputs are validated before persistence.
- Assessments remain isolated and reproducible.
- New discovery and transformation capabilities can be added without redesigning the foundation.

---

**Core architectural principle:**

OpteraNova must not simply generate business reports from documents. It must build a structured, evidence-backed understanding of an organization that can support increasingly sophisticated analysis and transformation.
