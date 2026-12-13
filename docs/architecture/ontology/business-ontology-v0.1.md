# OpteraNova — Business Ontology v0.1

**Version:** 0.1  
**Status:** Initial implementation specification  
**Scope:** Hybrid  
**Process Modeling:** Progressive  
**Entity Identity:** Canonical concepts with company-specific instances

---

## 1. Purpose

The Business Ontology defines the shared semantic foundation of OpteraNova.

It provides a consistent way to represent organizations, business structures, processes, activities, resources, information, evidence, findings, opportunities, and transformation initiatives.

The ontology is industry-agnostic. It defines reusable business concepts while allowing each company to have its own knowledge model.

The ontology is not a representation of a particular company's actual organization. It defines the concepts and relationships through which company-specific knowledge can be represented.

## 2. Architectural Model

The architecture separates three concerns:

### 2.1 Canonical Ontology

Defines reusable concepts, attributes, relationship types, and semantic constraints.

Examples:

- Organization
- BusinessFunction
- BusinessProcess
- Activity
- Product
- Resource
- KPI
- Finding
- Opportunity
- Initiative

Canonical concepts are shared across all company assessments.

### 2.2 Company Knowledge Graph

Contains company-specific instances of canonical concepts.

Examples:

- Caterpillar Energy Solutions
- Manufacturing at Caterpillar Energy Solutions
- Gas Engine Production
- Quality Testing

Company-specific instances reference canonical concept types but have their own identities and properties.

### 2.3 Evidence and Assertion Layer

Stores claims about company-specific entities and relationships, together with their supporting evidence and epistemic status.

This layer makes the knowledge graph traceable and prevents unsupported AI-generated assumptions from becoming established facts.

## 3. Core Ontology Domains

The ontology uses six conceptual domains.

### A. Organization

- Organization
- BusinessUnit
- BusinessFunction
- Role

### B. Business Structure

- BusinessProcess
- Activity
- Product
- Service
- CustomerSegment

### C. Business Resources

- Resource
- System
- KPI

### D. Information

- InformationAsset
- Document

### E. Evidence and Knowledge

- Evidence
- Assertion

### F. Discovery and Transformation

- Finding
- Opportunity
- Initiative

The domains are organizational groupings, not separate databases or mandatory execution boundaries.

## 4. Entity Definitions

Every entity has:

- A unique instance identifier.
- A canonical type.
- A company or assessment context where applicable.
- A set of validated attributes.
- Optional references to supporting assertions and evidence.

Initial canonical types:

| Entity           | Purpose                                     |
| ---------------- | ------------------------------------------- |
| Organization     | A company or organization                   |
| BusinessUnit     | An organizational unit                      |
| BusinessFunction | A business responsibility area              |
| Role             | An organizational role                      |
| BusinessProcess  | A process that produces a business outcome  |
| Activity         | A specific unit of work                     |
| Product          | A tangible or digital product               |
| Service          | A service provided by an organization       |
| CustomerSegment  | A group of customers                        |
| Resource         | A resource used by the business             |
| System           | A software or technology system             |
| KPI              | A performance indicator                     |
| InformationAsset | A meaningful information or knowledge asset |
| Document         | An information source                       |
| Evidence         | A traceable source passage or data item     |
| Assertion        | A claim about an entity or relationship     |
| Finding          | An analytical observation                   |
| Opportunity      | A potential improvement opportunity         |
| Initiative       | A proposed transformation action            |

The initial model deliberately excludes detailed industry-specific concepts from the canonical core.

Domain extensions can introduce additional concepts without changing the identity of the core ontology.

## 5. Relationship Definitions

Relationships are typed, directional, and independently identifiable.

Initial relationship vocabulary:

| Source           | Relationship      | Target           |
| ---------------- | ----------------- | ---------------- |
| Organization     | has_unit          | BusinessUnit     |
| Organization     | has_function      | BusinessFunction |
| BusinessUnit     | performs          | BusinessFunction |
| BusinessFunction | contains_process  | BusinessProcess  |
| BusinessProcess  | contains_activity | Activity         |
| Activity         | assigned_to       | Role             |
| Activity         | uses_resource     | Resource         |
| Activity         | uses_system       | System           |
| Organization     | offers            | Product          |
| Organization     | provides          | Service          |
| Product          | targets           | CustomerSegment  |
| Service          | targets           | CustomerSegment  |
| BusinessProcess  | measured_by       | KPI              |
| Document         | describes         | Entity           |
| Finding          | derived_from      | Evidence         |
| Opportunity      | addresses         | Finding          |
| Initiative       | realizes          | Opportunity      |
| Initiative       | measured_by       | KPI              |

Additional relationships can be introduced through versioned ontology extensions.

A relationship does not automatically imply that it is confirmed. Its existence as a knowledge assertion must be supported by evidence or explicitly marked as inferred or hypothetical.

## 6. Identity Model

The ontology distinguishes canonical concept identity from company-specific instance identity.

Example:

Canonical concept:

- Type: BusinessFunction
- ID: business_function

Company-specific instances:

- ID: org_001:manufacturing
- ID: org_002:manufacturing

Both instances share the same canonical type but represent different company contexts.

Rules:

1. Canonical type identifiers are stable and globally reusable.
2. Company-specific entity IDs are unique within the platform.
3. Company-specific attributes must not modify the canonical definition.
4. Unknown or organization-specific concepts can be represented using controlled extensions.
5. Similarity between two instances does not automatically establish identity or equivalence.

## 7. Progressive Process Modeling

Process modeling follows a progressive approach.

### Level 0: Business Function

Example: Manufacturing.

### Level 1: Business Process

Example: Engine Production.

### Level 2: Activity

Example: Assembly.

### Level 3: Operational Detail

Examples:

- Inputs and outputs
- Responsible roles
- Used resources
- Used systems
- Preconditions and dependencies
- Duration and frequency

The system must only create a more detailed level when sufficient evidence is available.

Missing details remain unknown. The system must not invent activities, responsibilities, or process sequences.

A partially understood process is a valid knowledge model.

## 8. Evidence and Assertion Model

Assertions represent claims about company knowledge.

An assertion can refer to:

- An entity attribute.
- A relationship between two entities.
- A business process characteristic.
- A finding or opportunity.

Each assertion contains:

- Subject
- Predicate
- Object or value
- Epistemic status
- Evidence references
- Optional confidence score
- Creation and validation timestamps

Epistemic statuses:

| Status     | Meaning                                  |
| ---------- | ---------------------------------------- |
| Confirmed  | Directly supported by available evidence |
| Inferred   | Derived from one or more evidence items  |
| Hypothesis | Plausible but requires validation        |
| Unknown    | Not sufficiently established             |

Unknown is primarily a state of knowledge or an assessment gap. It should not be treated as evidence that a proposition is false.

Evidence records should include:

- Source type
- Source identifier
- Source URL or document reference
- Page number or text location where available
- Extracted passage
- Retrieval timestamp
- Content hash where appropriate

A single assertion may have multiple evidence items. Contradictory evidence must be preserved rather than silently overwritten.

## 9. Finding, Opportunity, and Initiative

These three concepts must remain distinct.

**Finding:** What the analysis has identified.

**Opportunity:** What could potentially be improved.

**Initiative:** What the organization could implement.

Example:

- Finding: A publicly available document describes several separate quality-testing activities.
- Opportunity: Investigate whether testing information could be consolidated for easier analysis.
- Initiative: Assess and prototype a unified quality information dashboard.

The finding must be supported by evidence. The opportunity requires validation. The initiative is a proposal, not proof of an existing company problem.

## 10. Data and Validation Principles

1. Every company-specific entity must reference a canonical type or a registered extension.
2. Every relationship must use a registered relationship type.
3. Relationship endpoints must reference valid entities.
4. Evidence must retain source provenance.
5. Assertions must not be confused with raw extracted text.
6. Inferred and hypothetical information must remain distinguishable from confirmed information.
7. Process detail must grow only when supported by evidence.
8. Conflicting information must be retained with provenance and validation status.
9. Ontology changes must be versioned.
10. Company-specific information must remain isolated by assessment or organization context.

## 11. Implementation Boundary

Version 0.1 defines the semantic contract, not the final storage technology.

The first implementation should use:

- YAML for canonical ontology definitions.
- Pydantic models for runtime validation.
- JSON-compatible entity and relationship records.
- A relational persistence model for initial storage.
- A graph-oriented query abstraction where relationship traversal is required.

A dedicated graph database is not mandatory for the first version.

## 12. Initial Implementation Goal

The first implementation should demonstrate:

1. Loading and validating the canonical ontology.
2. Creating company-specific entity instances.
3. Creating typed relationships.
4. Extracting assertions from website and document sources.
5. Connecting assertions to evidence.
6. Distinguishing confirmed information from inference and hypotheses.
7. Building a queryable company knowledge graph.
8. Exporting the graph in a portable JSON format.

The first demonstration company is Caterpillar Energy Solutions. Its public information is used as an external demonstration dataset, not as verified internal operational knowledge or an indication of affiliation.

---

**Core architectural principle:**

The ontology defines what business concepts mean.  
The knowledge graph represents what is known about a particular company.  
Evidence explains why that knowledge should be trusted.
