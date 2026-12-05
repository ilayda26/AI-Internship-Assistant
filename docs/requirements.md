# AI-Powered Internship & Early-Career Application Assistant

## Software Requirements Specification

**Version:** 1.0

---

# 1. Introduction

## 1.1 Purpose

The purpose of this project is to develop an expandable AI-powered web application that connects students and recent graduates with suitable internship and entry-level job opportunities.

The system will provide explainable job matching, evidence-based skill assessment, hypothetical skill simulations, CV management and application tracking.

## 1.2 Scope

The initial target market is Germany. The platform will support company-published job opportunities and manually curated external listings.

Students will be able to apply directly through the platform or through external company websites. Companies will be able to publish opportunities, review candidates and discover students who have given permission to make their profiles visible.

The project is developed as an individual academic project, with the potential for future commercial development and international expansion.

## 1.3 Definitions

- **Match Score:** A model-specific measure of how closely a candidate's profile matches job requirements. It is not a probability of employment.
- **Supporting Evidence:** Profile information such as projects, education or experience associated with a skill. It does not independently verify expertise.
- **Internal Application:** An application submitted directly through the platform.
- **External Application:** An application completed on another website and tracked by the student.
- **Skill Evidence Map:** A feature connecting job requirements with skills and supporting evidence in a candidate's profile.

# 2. Overall Description

## 2.1 User Roles

The platform will have three main user roles:

- **Student:** University students, interns, recent graduates and early-career job seekers.
- **Company:** Employers and authorised recruiters who manage job opportunities and review applicants.
- **Administrator:** Authorised platform staff responsible for managing accounts, reports and external job listings.

## 2.2 Operating Environment

The application will be developed as a responsive web application.

It will initially be developed and tested locally using synthetic student profiles and job listings. Real external listings will only be included when their sources and publication permissions have been verified.

## 2.3 Selected Technology Stack

| Component | Selected Technology | Purpose |
|---|---|---|
| Frontend | React with JavaScript | User interface and dashboards |
| Frontend Build Tool | Vite | Development and production builds |
| Styling | Tailwind CSS | Responsive interface styling |
| Backend | Python with FastAPI | REST API and business logic |
| Database | PostgreSQL | Relational data storage |
| Database ORM | SQLAlchemy | Database models and queries |
| Database Migrations | Alembic | Database schema management |
| Data Validation | Pydantic | API data validation |
| AI Baseline | scikit-learn | Initial text processing and matching |
| Semantic Matching | Sentence Transformers | Semantic comparison of profiles and job requirements |
| Testing | Pytest | Backend and AI testing |
| API Testing | Postman | Manual API testing |
| Version Control | Git and GitHub | Source control and documentation |

An external Large Language Model (LLM) API may be evaluated later for grounded CV suggestions and natural-language explanations. It is not a mandatory dependency for the initial matching system.

Any provider must be evaluated for cost, privacy, data handling and suitability before student profile or CV data is shared.

## 2.4 Technology Rationale

- React provides reusable components for student, company and administrator interfaces.
- Python and FastAPI allow the backend and AI components to use the same programming language, reducing development complexity.
- PostgreSQL is selected over MongoDB because the project contains structured relationships between users, companies, job listings, skills, applications and invitations.
- SQLAlchemy will simplify database operations and management.
- The initial architecture will follow a modular monolith approach rather than microservices. This keeps development manageable while maintaining clear module boundaries.
- Semantic matching will be introduced after implementing and evaluating a transparent baseline matching system.

# 3. Functional Requirements and Acceptance Criteria

Each requirement has a unique ID and an implementation status.

Status definitions:

- **Planned:** Not yet started.
- **In Progress:** Implementation has started.
- **Implemented:** Development is complete, but testing is not complete.
- **Tested:** Relevant tests have been completed successfully.

## 3.1 Student Module

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-S01 | Register and log in | Valid registration creates an account; invalid credentials are rejected. | Planned |
| FR-S02 | Create and edit profile | Valid changes are saved and visible to the profile owner. | Planned |
| FR-S03 | Manage education | Education entries can be added, edited and removed. | Planned |
| FR-S04 | Manage technical and soft skills | Skill changes are saved in the student profile. | Planned |
| FR-S05 | Manage work experience | Experience entries can be added, edited and removed. | Planned |
| FR-S06 | Manage projects | Project descriptions and associated skills are saved. | Planned |
| FR-S07 | Add GitHub and portfolio links | Valid links are stored; malformed links are rejected. | Planned |
| FR-S08 | Set career preferences | Preferences are saved and available for job filtering. | Planned |
| FR-S09 | Search and filter jobs | Results satisfy the selected filters. | Planned |
| FR-S10 | View job details | Job details display requirements and application methods. | Planned |
| FR-S11 | Save job opportunities | Saved opportunities appear in the student dashboard. | Planned |

## 3.2 Company Module

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-C01 | Register and log in | Valid company registration succeeds; invalid credentials are rejected. | Planned |
| FR-C02 | Manage company profile | Authorised company users can update their own profiles. | Planned |
| FR-C03 | Publish job opportunities | Valid and authorised job listings become visible. | Planned |
| FR-C04 | Edit and close job listings | Changes are saved; closed jobs stop accepting new applications. | Planned |
| FR-C05 | Define required and preferred skills | Both skill categories are stored separately. | Planned |
| FR-C06 | View applicants | Only applicants to authorised company listings are accessible. | Planned |
| FR-C07 | View candidate matching results | Authorised job-specific matching assessments are displayed. | Planned |
| FR-C08 | Update application status | Valid status updates become visible to the applicant. | Planned |

## 3.3 AI Matching Module

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-M01 | Analyse job requirements | Relevant requirements are identified from a test job listing. | Planned |
| FR-M02 | Analyse candidate profiles | Relevant skills, education and experience are identified. | Planned |
| FR-M03 | Calculate matching scores | A valid comparison produces a score within the defined range. | Planned |
| FR-M04 | Recommend opportunities | Active jobs are ranked according to the documented matching methodology. | Planned |
| FR-M05 | Explain matching results | Explanations reference actual job and profile information. | Planned |
| FR-M06 | Identify skill gaps | Missing or insufficiently demonstrated skills are identified without assuming that unreported skills are absent. | Planned |
| FR-M07 | Distinguish required and preferred qualifications | Required and preferred qualifications are evaluated separately. | Planned |
| FR-M08 | Categorise job suitability | Apply Now, Stretch or Not Yet categories are displayed without preventing applications. | Planned |

## 3.4 Skill Evidence Map

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-E01 | Associate job requirements with skills | Relevant profile skills are connected to job requirements. | Planned |
| FR-E02 | Identify supporting evidence | Relevant projects and experience are displayed with their sources. | Planned |
| FR-E03 | Distinguish self-reported skills | Skills without supporting evidence are labelled accordingly. | Planned |
| FR-E04 | Identify insufficient evidence | Missing or insufficient information is clearly identified. | Planned |
| FR-E05 | Suggest evidence improvements | Suggestions request relevant information without inventing qualifications. | Planned |

## 3.5 What-If Skill Simulator

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-W01 | Select hypothetical skills | Selected skills are added to a temporary simulation profile. | Planned |
| FR-W02 | Recalculate matching results | The same matching methodology evaluates the simulated profile. | Planned |
| FR-W03 | Compare matching results | Original and simulated results are displayed. | Planned |
| FR-W04 | Explain simulation changes | Changes in matching results and relevant requirements are explained. | Planned |
| FR-W05 | Preserve original profile | Simulations do not modify the original student profile. | Planned |

## 3.6 CV Management Module

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-V01 | Generate CV from profile | A CV can be populated using available profile information. | Planned |
| FR-V02 | Select CV template | One or two predefined templates are available. | Planned |
| FR-V03 | Edit CV content | Changes are reflected in the CV. | Planned |
| FR-V04 | Preview CV | The preview reflects the current content and layout. | Planned |
| FR-V05 | Export CV as PDF | A readable PDF document is generated. | Planned |
| FR-V06 | Save CV | Saved CV information can be reopened and updated. | Planned |
| FR-V07 | Generate job-specific AI suggestions | Suggestions use actual profile evidence and job requirements; changes require user approval. | Planned |
| FR-V08 | Upload existing PDF CV | Valid PDF files are securely stored and accessible to their owner. | Planned |
| FR-V09 | Validate CV uploads | Unsupported or invalid files are rejected. | Planned |
| FR-V10 | Delete uploaded CV | The uploaded file is removed from available documents, subject to applicable retention rules. | Planned |

The CV builder will remain a supporting feature rather than a separate advanced CV creation product.

## 3.7 Application Management Module

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-A01 | Submit internal application | A valid application with a selected CV creates a company-accessible application record. | Planned |
| FR-A02 | View application history | Students can view their own application records. | Planned |
| FR-A03 | Update application status | Only authorised status changes are saved. | Planned |
| FR-A04 | Add private notes | Personal notes are visible only to the student. | Planned |
| FR-A05 | Record application deadlines | Deadlines are saved and displayed. | Planned |
| FR-A06 | View application dashboard | Applications are organised by status. | Planned |
| FR-A07 | Open external application | The original application URL opens; no application is automatically submitted. | Planned |
| FR-A08 | Confirm external application | Student confirmation creates a self-reported application record. | Planned |
| FR-A09 | Prevent applications to closed jobs | New internal applications to closed listings are rejected. | Planned |
| FR-A10 | Prevent duplicate applications | Repeated submissions do not create duplicate application records. | Planned |

### Application Statuses

The application tracking system will support the following statuses:

- Saved
- Planned
- Applied
- Under Review
- Interview
- Rejected
- Offer Received
- Withdrawn

Not every application must pass through every status. Saved and Planned are tracking states rather than submitted applications.

## 3.8 Job Management Module

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-J01 | Distinguish listing sources | Company-published and external listings are recorded separately. | Planned |
| FR-J02 | Define application methods | External curated listings permit only external applications; company listings support either method. | Planned |
| FR-J03 | Store original URL | External listings cannot be published without a valid original URL. | Planned |
| FR-J04 | Display listing source | External origin and application destination are clearly displayed. | Planned |
| FR-J05 | Archive expired listings | Expired listings are excluded from active recommendations. | Planned |
| FR-J06 | Detect duplicate listings | Existing external listing URLs are detected before publication. | Planned |
| FR-J07 | Report invalid listings | Student reports become available for administrator review. | Planned |

## 3.9 Application Invitation Module

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-I01 | Discover consenting candidates | Only permitted professional information from opted-in candidates is discoverable. | Planned |
| FR-I02 | Send job-specific invitations | Authorised companies can invite consenting candidates to their own active jobs. | Planned |
| FR-I03 | Notify students | Successful invitations appear in the student dashboard. | Planned |
| FR-I04 | Accept or decline invitations | Invitation status changes without automatically submitting an application. | Planned |
| FR-I05 | View invitation history | Only authorised invitation records are displayed. | Planned |
| FR-I06 | Prevent duplicate invitations | Repeated invitations for the same candidate and job are rejected. | Planned |
| FR-I07 | Enforce discovery consent | Revoking consent prevents future discovery access and invitations. | Planned |

## 3.10 Administration Module

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-AD01 | Manage user accounts | Administrators can review user accounts. | Planned |
| FR-AD02 | Manage job listings | Administrators can moderate inappropriate listings. | Planned |
| FR-AD03 | Review reports | Submitted reports appear in the administrator dashboard. | Planned |
| FR-AD04 | Suspend accounts or listings | Suspended accounts or listings lose relevant access or visibility. | Planned |
| FR-AD05 | Add external listings manually | Valid and permitted external listings can be published. | Planned |
| FR-AD06 | Edit or remove external listings | Changes are saved and removed listings are no longer active. | Planned |
| FR-AD07 | Record verification dates | The last manual verification date is stored. | Planned |
| FR-AD08 | Review expired listings | Expired listings can be archived or updated after verification. | Planned |

# 4. Non-Functional Requirements

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| NFR-01 | Security | Passwords are securely hashed and server-side role and ownership checks are enforced. | Planned |
| NFR-02 | Privacy | Profiles are private by default; discovery consent is revocable and CVs are not automatically shared. | Planned |
| NFR-03 | Usability | Representative users can complete essential workflows without technical assistance. | Planned |
| NFR-04 | Performance | Target standard API requests within 2 seconds and single-job matching within 5 seconds under documented test conditions. | Planned |
| NFR-05 | Scalability | The system is tested with at least 1,000 synthetic profiles and 1,000 job listings. | Planned |
| NFR-06 | Maintainability | Code is organised into modules with documented interfaces. | Planned |
| NFR-07 | Explainability | Every completed matching assessment includes supporting explanations. | Planned |
| NFR-08 | Fairness | Controlled tests changing irrelevant personal attributes do not alter matching results. | Planned |
| NFR-09 | Responsiveness | Essential workflows function on mobile, tablet and desktop. | Planned |
| NFR-10 | Reliability | Invalid inputs and service failures do not corrupt stored data. | Planned |
| NFR-11 | Testability | Automated tests cover critical business logic. | Planned |
| NFR-12 | AI Integrity | AI explanations and CV suggestions do not invent candidate qualifications. | Planned |
| NFR-13 | Accessibility | Essential workflows support keyboard navigation and labelled inputs. | Planned |

Performance, scalability and usability targets are provisional. The testing environment, sample sizes and thresholds will be specified in the testing plan.

# 5. Business Rules

- External listings are manually curated by administrators. Their source, original URL, last checked date and deadline must be recorded where available.
- Only information that may legally and appropriately be republished can be included in external listings.
- The platform must not imply a partnership with an external employer without an actual agreement.
- Listing source and application method are separate attributes.
- Curated external listings cannot accept internal applications or receive student CVs automatically.
- Internal application statuses are managed by authorised employers. Students can withdraw their applications.
- External application statuses are self-reported by students. Opening an application URL does not prove that an application was submitted.
- Candidate discovery is optional and requires student consent.
- Companies discovering candidates can access permitted professional information only, not private contact details or uploaded CVs.
- Students can revoke their discovery consent.
- Application invitations are limited to authorised companies, consenting students and the company's own active job listings.
- Accepting an invitation does not automatically submit an application.
- Uploaded PDFs are treated as documents. Profile information is entered or edited manually.
- Automatic CV parsing and direct editing of uploaded PDF files are outside the initial scope.
- Matching scores and suitability categories are advisory, not hiring probabilities or automatic rejection decisions.
- Supporting evidence does not independently verify a candidate's expertise or authorship.
- GitHub links alone do not verify skills.
- Hypothetical skills in the What-If Simulator do not become verified skills or modify the original profile.
- CV suggestions require student approval and must not invent experience.
- Before real deployment, GDPR and EU AI Act obligations, data retention, deletion, employer verification and AI provider data handling must be assessed.

## 5.1 Job Data for the German Market

Job listings should support the following information:

- Job title
- Employer
- Description
- Country and city
- Work model (On-site, Hybrid, Remote)
- Employment type
- Mandatory or voluntary internship type, where applicable
- Duration
- Weekly working hours
- Start date
- Application deadline
- Salary and currency, where available
- Language requirements
- Required skills
- Preferred skills
- Listing source
- Application method

Unknown information must remain unknown rather than being fabricated.

The database should support future international expansion.

# 6. User Workflows

## 6.1 Student Workflow

Register → Complete profile → Upload or create CV → Search or discover opportunities → Review matching results and supporting evidence → Optionally simulate skills and request CV suggestions → Apply internally or visit an external website → Track application progress.

## 6.2 Company Workflow

Register → Complete company profile → Publish job opportunity → Review authorised applicants and consenting discoverable candidates → Inspect matching results and evidence → Optionally invite candidates → Manage applications → Close job listing.

## 6.3 Administrator Workflow

Review accounts and reports → Moderate listings → Verify external listing sources and permissions → Manually add external listings → Check listing validity → Update or archive listings.

# 7. Acceptance and Evaluation Strategy

The acceptance criteria in Section 3 provide traceability to functional tests.

The application will be evaluated using:

- Unit testing
- Integration testing
- End-to-end testing
- Authentication and access-control testing
- AI matching evaluation
- Explainability evaluation
- Skill evidence classification evaluation
- Missing-information handling tests
- What-If simulation consistency tests
- Controlled fairness tests

The AI matching system will be evaluated using labelled and representative candidate-profile and job-description pairs.

A structured baseline matching approach will be compared with the selected semantic matching approach.

Evaluation metrics, datasets and performance thresholds will be defined in the AI methodology and testing documentation before the final evaluation.

Limited prototype testing cannot establish real hiring outcomes or guarantee the absence of bias.

# 8. Feature Prioritisation

The MoSCoW prioritisation method will be used to organise development.

| Priority | Features |
|---|---|
| Must Have | Authentication, profiles, job management, search and filtering, AI matching and explanations, Skill Evidence Map, What-If Simulator, internal and external applications, application tracking. |
| Should Have | Basic CV builder, PDF upload, job-specific AI suggestions (FR-V07), GitHub links, consent-based candidate discovery, application invitations, basic admin panel and controlled external listings. |
| Could Have | Email notifications and expanded company verification workflow. |
| Future Development | Automated external job ingestion, automatic CV parsing, advanced GitHub analysis, multilingual CV generation, advanced CV editor, real-time messaging, interview preparation, automated rejection feedback and automated external applications. |

Should-have features remain part of the planned project scope. Prioritisation determines implementation order, not whether an agreed feature is removed.

# 9. Remaining Design Decisions and Constraints

The following decisions will be finalised during technical development:

- Matching algorithm, weighting system and suitability thresholds.
- AI evaluation dataset and evaluation metrics.
- External job sources and republication permissions.
- CV upload limits and document retention periods.
- Account and company verification procedures.
- Application status transition rules.
- Deployment environment and hosting arrangements.

The initial implementation is an individual academic prototype. Production readiness and legal compliance have not yet been established.

# 10. Requirement Status Lifecycle

Each requirement will be tracked using the following statuses:

| Status | Meaning |
|---|---|
| Planned | Implementation has not started. |
| In Progress | Implementation has started. |
| Implemented | Code is complete, but verification is not complete. |
| Tested | Relevant tests have passed successfully. |

All requirements initially have the status **Planned**.

Status changes will be documented in this file as development progresses. Requirements should only be marked as Tested after the relevant tests have been completed successfully.

Status updates should be committed to Git together with the related implementation or test changes.

# 11. Future Development

The system will be designed with modular components to support future expansion.

Potential future developments include:

- Additional international job markets.
- More authorised job listing integrations.
- Advanced CV tools and multilingual CV generation.
- More detailed GitHub project analysis.
- Additional employer recruitment features.
- Expanded AI-powered career guidance.

The initial implementation will focus on delivering a functional, reliable and explainable platform before introducing these additional capabilities.