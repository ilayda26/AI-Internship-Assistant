# Software Requirements Specification
## CareerPath – AI-Powered Internship & Early-Career Application Assistant

**Version:** 2.0

## 1. Introduction

### 1.1 Purpose

CareerPath is an AI-powered web application designed to help university students, recent graduates and early-career candidates discover suitable internship and entry-level opportunities.

The platform compares candidate profiles with job requirements and provides understandable explanations of matching results. It also connects skills with supporting evidence from projects and experience, helping students understand their strengths and identify areas that may need improvement.

### 1.2 Scope

The initial implementation focuses on the German job market.

The application will support:
- Student profiles and career preferences.
- Company profiles and job listings.
- AI-supported job matching and explanations.
- Evidence-based skill assessment.
- CV management.
- Internal and external job applications.
- Application tracking.

The project is developed as an individual academic project, with potential for future expansion.

### 1.3 Main Differentiating Features

**Explainable AI Job Matching**

Instead of displaying only a matching percentage, CareerPath explains which candidate skills and qualifications correspond to job requirements and why an opportunity is recommended.

**Skill Evidence Map**

The system connects skills with supporting information from projects and work experience. It distinguishes between self-reported skills and skills supported by profile evidence.

These two features form the central identity of CareerPath.

A What-If Skill Simulator may be introduced as an additional feature if development time allows.

## 2. Overall Description

### 2.1 User Roles

- **Student:** Creates a profile, explores opportunities, reviews matching results and manages applications.
- **Company:** Creates a company profile, publishes opportunities and manages applications to its own listings.
- **Administrator:** Manages users, moderates listings and manually adds permitted external opportunities.

### 2.2 Target Market

The first implementation focuses on students and recent graduates looking for internships and entry-level positions in Germany.

### 2.3 Approved Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React + JavaScript | User interface |
| Frontend tooling | Vite | Development and build tooling |
| Styling | CSS | Interface design and responsive layouts |
| Backend | Python + FastAPI | REST API and application logic |
| Database | PostgreSQL | Relational data storage |
| Database access | SQLAlchemy | Database models and queries |
| Database migrations | Alembic | Database schema management |
| Data validation | Pydantic | API data validation |
| AI/NLP baseline | scikit-learn | Structured matching and baseline evaluation |
| Semantic matching | Sentence Transformers | Semantic comparison of profiles and job requirements |
| Testing | Pytest | Backend and AI testing |
| Version control | Git and GitHub | Source control and documentation |

An external AI API may be evaluated for natural-language explanations and other grounded AI features. Its use will depend on technical suitability, cost and data privacy considerations.

### 2.4 Technology Rationale

- React and Vite provide a suitable environment for building a responsive and component-based frontend.
- Python and FastAPI support backend development and provide access to Python's AI and NLP ecosystem.
- PostgreSQL is appropriate because users, companies, jobs, skills, projects and applications have structured relationships.
- SQLAlchemy and Alembic support database operations and schema management.
- A modular monolithic architecture will be used to keep development manageable for an individual developer.

Microservices and unnecessary infrastructure complexity are outside the initial scope.

## 3. Functional Requirements and Acceptance Criteria

Requirements are grouped by user role and system functionality.

### 3.1 Student Requirements (S)

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-S01 | Register and log in | Valid accounts can authenticate successfully. | Planned |
| FR-S02 | Create and edit profile | Profile changes are saved and displayed correctly. | Planned |
| FR-S03 | Manage education | Education information can be added and edited. | Planned |
| FR-S04 | Manage skills | Technical and soft skills can be added and updated. | Planned |
| FR-S05 | Manage experience | Work experience can be added and edited. | Planned |
| FR-S06 | Manage projects | Projects and associated skills can be stored. | Planned |
| FR-S07 | Add portfolio links | Valid GitHub and portfolio links can be stored. | Planned |
| FR-S08 | Set career preferences | Students can select preferred job roles and interests. | Planned |
| FR-S09 | Search and filter opportunities | Results correspond to selected search criteria. | Planned |
| FR-S10 | View job details | Job requirements and application methods are displayed. | Planned |
| FR-S11 | Save opportunities | Saved opportunities are available in the student's account. | Planned |

### 3.2 Company Requirements (C)

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-C01 | Company registration and login | Company accounts can authenticate successfully. | Planned |
| FR-C02 | Manage company profile | Company information can be created and updated. | Planned |
| FR-C03 | Publish job opportunities | Authorised companies can publish valid listings. | Planned |
| FR-C04 | Edit and close listings | Companies can update or close their own listings. | Planned |
| FR-C05 | Define job requirements | Required and preferred skills can be specified. | Planned |
| FR-C06 | Review applicants | Companies can view applications to their own listings. | Planned |
| FR-C07 | View matching information | Matching explanations are available for authorised applications. | Planned |

### 3.3 AI Job Matching Requirements (M)

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-M01 | Analyse job requirements | Required and preferred qualifications are identified. | Planned |
| FR-M02 | Analyse candidate profiles | Relevant skills, education, projects and experience are considered. | Planned |
| FR-M03 | Calculate match score | A consistent, documented matching method produces a score. | Planned |
| FR-M04 | Recommend opportunities | Opportunities are ranked according to profile relevance. | Planned |
| FR-M05 | Explain matching results | Explanations refer to actual profile and job information. | Planned |
| FR-M06 | Identify skill gaps | Missing requirements and missing evidence are distinguished. | Planned |
| FR-M07 | Categorise suitability | Apply Now, Stretch and Not Yet categories can be displayed with explanations. | Planned |
| FR-M08 | Handle insufficient information | The system requests additional information rather than generating unsupported recommendations. | Planned |

### 3.4 Skill Evidence Map Requirements (E)

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-E01 | Associate skills with job requirements | Relevant candidate skills are connected to job requirements. | Planned |
| FR-E02 | Identify supporting evidence | Related projects or experience are displayed. | Planned |
| FR-E03 | Distinguish self-reported skills | Skills without supporting evidence are labelled accordingly. | Planned |
| FR-E04 | Identify insufficient evidence | Missing or insufficient supporting information is highlighted. | Planned |
| FR-E05 | Suggest evidence improvements | Suggestions are based on actual profile and job information. | Planned |

### 3.5 CV Management Requirements (V)

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-V01 | Upload existing CV | Students can upload a PDF CV. | Planned |
| FR-V02 | Manage CV information | Extracted or manually entered information can be reviewed and edited. | Planned |
| FR-V03 | Generate CV from profile | A basic CV can be generated using profile information. | Planned |
| FR-V04 | Select CV template | One or two predefined templates are available. | Planned |
| FR-V05 | Preview and export CV | Students can preview and download a readable PDF. | Planned |
| FR-V06 | Generate job-specific suggestions | Optional suggestions use actual profile information and job requirements and require user approval. | Planned |

Advanced CV design tools, automatic multilingual translation and extensive template customisation are outside the initial scope.

### 3.6 Application Management Requirements (A)

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-A01 | Submit internal application | A valid application can be submitted through CareerPath. | Planned |
| FR-A02 | Record external applications | Students can record applications completed on external websites. | Planned |
| FR-A03 | View application history | Students can review their own applications. | Planned |
| FR-A04 | Track application status | Application statuses can be managed and displayed. | Planned |
| FR-A05 | Add private notes | Students can save notes about applications. | Planned |
| FR-A06 | Prevent duplicate applications | Repeated internal submissions are rejected. | Planned |
| FR-A07 | Prevent applications to closed listings | Closed opportunities do not accept new applications. | Planned |

### 3.7 Job Management Requirements (J)

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-J01 | Manage listing sources | Company and external listings are identified separately. | Planned |
| FR-J02 | Define application methods | Internal and external application methods are clearly specified. | Planned |
| FR-J03 | Store original application URL | External listings include a valid application destination. | Planned |
| FR-J04 | Display job information | Relevant location, duration, requirements and other available details are displayed. | Planned |
| FR-J05 | Manage expired listings | Expired listings are excluded from active recommendations. | Planned |

External listings will be manually curated by administrators. Automated job scraping and ingestion are outside the initial scope.

### 3.8 Administration Requirements (AD)

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| FR-AD01 | Manage user accounts | Administrators can review and manage accounts. | Planned |
| FR-AD02 | Moderate job listings | Inappropriate listings can be reviewed and removed. | Planned |
| FR-AD03 | Add external listings | Permitted external opportunities can be added manually. | Planned |
| FR-AD04 | Verify listing information | Source and last verification date are recorded. | Planned |

## 4. Optional Future Feature

### 4.1 What-If Skill Simulator

This feature is not part of the mandatory initial implementation.

If development time allows, students will be able to select a hypothetical skill and compare their original matching results with a simulated profile.

| ID | Requirement | Acceptance Criteria | Priority |
|---|---|---|---|
| FR-W01 | Select hypothetical skills | Selected skills are added to a temporary scenario. | Could |
| FR-W02 | Recalculate matching | The same matching method evaluates the hypothetical scenario. | Could |
| FR-W03 | Compare results | Original and simulated results are displayed. | Could |
| FR-W04 | Explain changes | Changes in matching results are explained. | Could |
| FR-W05 | Preserve original profile | Simulations do not modify the actual profile. | Could |

Simulated skills must never be treated as demonstrated or verified skills.

## 5. Non-Functional Requirements

| ID | Requirement | Acceptance Criteria | Status |
|---|---|---|---|
| NFR-01 | Security | Passwords are securely hashed and access is authorised. | Planned |
| NFR-02 | Privacy | Student profiles and CVs are private by default. | Planned |
| NFR-03 | Usability | Essential workflows can be completed through a clear interface. | Planned |
| NFR-04 | Performance | API and matching response times are evaluated under documented test conditions. | Planned |
| NFR-05 | Maintainability | Code is organised into understandable modules. | Planned |
| NFR-06 | Explainability | Matching results include supporting explanations. | Planned |
| NFR-07 | Fairness | Controlled tests examine the effect of irrelevant personal attributes. | Planned |
| NFR-08 | Responsiveness | Essential features work on desktop, tablet and mobile. | Planned |
| NFR-09 | Reliability | Invalid input and errors do not corrupt stored information. | Planned |
| NFR-10 | Testability | Critical business logic has automated tests. | Planned |
| NFR-11 | AI Integrity | The system does not invent candidate qualifications or supporting evidence. | Planned |

## 6. Business Rules

- The initial market is Germany.
- Company listings and manually curated external listings must be distinguishable.
- External applications are completed on the original employer website.
- Internal applications are submitted through CareerPath.
- Students must be able to control access to their profile information.
- Matching scores are advisory indicators, not probabilities of employment.
- Required and preferred qualifications must be evaluated separately.
- Self-reported skills must not automatically be considered verified.
- Projects and experience are supporting evidence, not independent proof of expertise.
- Missing information must not be interpreted as proof that a candidate lacks a skill.
- AI-generated recommendations must be grounded in available profile and job information.
- Students retain control over CV content and application decisions.

## 7. User Workflows

**Student Workflow**

Register → Complete Profile → Add Skills and Projects → Upload or Create CV → Select Career Interests → Explore Opportunities → Review Matching Results and Skill Evidence → Apply Internally or Externally → Track Applications.

**Company Workflow**

Register → Create Company Profile → Publish Opportunity → Review Applicants → Review Relevant Matching Information → Manage Applications.

**Administrator Workflow**

Manage Accounts → Review Reports → Moderate Listings → Add and Verify Permitted External Opportunities.

## 8. Testing and Evaluation Strategy

The project will be evaluated through:

- Unit testing of backend functionality.
- Integration testing of API and database operations.
- Authentication and access-control testing.
- Frontend workflow testing.
- AI matching evaluation using representative synthetic candidate profiles and job descriptions.
- Comparison of matching results against manually prepared reference examples.
- Evaluation of explanation accuracy and evidence classification.
- Testing of missing-information handling.
- Controlled fairness testing.

The evaluation will discuss the limitations of the selected AI approach and will not claim to predict real recruitment outcomes.

## 9. Feature Prioritisation

| Priority | Features |
|---|---|
| Must Have | Authentication, student profiles, company profiles, job management, job search, AI matching, match explanations, Skill Evidence Map, internal/external applications and tracking. |
| Should Have | PDF CV upload, basic CV builder, basic administrative listing moderation and job-specific suggestions. |
| Could Have | What-If Skill Simulator and additional company-candidate discovery functionality. |
| Future | Advanced GitHub analysis, automated CV parsing, multilingual CV generation, automatic rejection feedback, automated job ingestion, messaging and advanced recruitment analytics. |

The initial implementation will prioritise the Must Have requirements. Should Have features will be implemented after the core system is functional. Could Have and Future features will not delay completion of the initial version.

## 10. Requirement Status Lifecycle

Each requirement is tracked using one of four statuses. Statuses must be updated as development progresses.

| Status | Meaning |
|---|---|
| Planned | Not yet started |
| In Progress | Implementation has started |
| Implemented | Code is complete but verification is not complete |
| Tested | Relevant tests have passed |

All requirements initially begin as Planned. Status changes should be committed to Git together with the related implementation or test changes.

## 11. Future Development

Possible future improvements include:
- Expanded job markets beyond Germany.
- More advanced skill simulations.
- Additional CV templates and languages.
- More detailed GitHub project analysis.
- Improved company recruitment workflows.
- Additional AI-supported career guidance.

These features are outside the initial implementation scope and may be considered after the core application has been completed and evaluated.