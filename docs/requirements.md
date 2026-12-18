# CareerPath — Software Requirements Specification

## 1. Project Overview

CareerPath is an AI-powered web application designed to help university students and recent graduates discover suitable internships and entry-level job opportunities.

The platform combines explainable job matching, skill evidence analysis, hypothetical skill simulation, career guidance and application management.

Companies can publish opportunities, review applications and evaluate candidate profiles based on relevant skills and supporting evidence.

The initial target market is Germany. However, the current system does not enforce geographical restrictions.

## 2. Project Objectives

- Simplify the internship and early-career job search process.
- Recommend opportunities based on candidate profiles and job requirements.
- Provide transparent explanations for matching results.
- Connect candidate skills with supporting evidence.
- Identify missing or insufficiently documented skills.
- Allow students to explore hypothetical skill improvements.
- Provide AI-assisted career guidance and CV suggestions.
- Support CV management and application tracking.
- Enable companies to manage opportunities and review applicants.
- Evaluate the functionality and reliability of the implemented system.

## 3. Target Users

### Students and Recent Graduates

Users searching for internships and entry-level employment opportunities.

### Companies

Employers publishing opportunities and reviewing submitted applications.

### Administrators

Authorised users responsible for manually adding external opportunities and closing listings.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js, Vite |
| Styling | CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Data Validation | Pydantic |
| Authentication | JWT |
| Natural Language Processing | scikit-learn, TF-IDF, Cosine Similarity |
| Primary AI Provider | Google Gemini |
| Secondary AI Provider | Groq, GPT-OSS |
| PDF Processing | ReportLab, pypdf |
| Automated Testing | unittest |
| Static Code Analysis | ESLint |
| Version Control | Git and GitHub |

## 5. Requirement Status

| Status | Description |
|---|---|
| Implemented | The feature has been developed. Full verification has not yet been completed. |
| Tested | The stated functional scenario has been successfully tested. |
| Partial | A limited version of the original requirement has been implemented. |
| Deferred | The feature is outside the current prototype scope. |

## 6. Functional Requirements

### 6.1 Student Management

| ID | Requirement | Status |
|---|---|---|
| FR-S01 | Register and log in as a student | Tested |
| FR-S02 | Create and update a personal profile | Tested |
| FR-S03 | Manage education information | Partial |
| FR-S04 | Add, update and remove skills | Tested |
| FR-S05 | Manage work experience information | Partial |
| FR-S06 | Add academic and personal project information | Partial |
| FR-S07 | Add GitHub and portfolio links as supporting evidence | Implemented |
| FR-S08 | Manage career preferences | Deferred |
| FR-S09 | Search and filter opportunities | Implemented |
| FR-S10 | View opportunity details | Tested |
| FR-S11 | Save opportunities for later | Implemented |

### 6.2 Company Management

| ID | Requirement | Status |
|---|---|---|
| FR-C01 | Register and log in as a company | Tested |
| FR-C02 | Create and update a company profile | Implemented |
| FR-C03 | Publish internship and entry-level opportunities | Tested |
| FR-C04 | Edit and close existing opportunities | Implemented |
| FR-C05 | Define required and preferred skills | Tested |
| FR-C06 | View submitted applications for owned opportunities | Tested |
| FR-C07 | View candidate matching results and supporting evidence | Tested |
| FR-C08 | Update application statuses | Tested |

### 6.3 AI-Powered Matching

| ID | Requirement | Status |
|---|---|---|
| FR-M01 | Analyse structured job requirements | Tested |
| FR-M02 | Evaluate relevant candidate profile information | Tested |
| FR-M03 | Calculate a profile matching score | Tested |
| FR-M04 | Rank and recommend relevant opportunities | Implemented |
| FR-M05 | Explain matching results | Tested |
| FR-M06 | Identify missing skill information | Tested |
| FR-M07 | Evaluate required and preferred skills separately | Tested |
| FR-M08 | Categorise matching results as Apply Now, Stretch or Not Yet | Implemented |

### 6.4 Skill Evidence Map

| ID | Requirement | Status |
|---|---|---|
| FR-E01 | Associate job requirements with candidate skills | Tested |
| FR-E02 | Display supporting evidence associated with skills | Tested |
| FR-E03 | Distinguish self-reported skills | Implemented |
| FR-E04 | Identify missing profile information | Tested |
| FR-E05 | Suggest improvements to skill documentation | Tested |

The system supports evidence such as academic projects, certificates and GitHub repositories.

Supporting evidence does not constitute independent verification of expertise or authorship.

### 6.5 What-If Skill Simulator

| ID | Requirement | Status |
|---|---|---|
| FR-W01 | Select hypothetical skills | Tested |
| FR-W02 | Recalculate matching results | Tested |
| FR-W03 | Compare original and simulated matching scores | Tested |
| FR-W04 | Display hypothetical skill status | Tested |
| FR-W05 | Preserve the original student profile | Tested |

The simulator evaluates hypothetical changes without permanently adding skills to the candidate's profile.

Simulation results represent changes in profile alignment rather than real-world hiring probabilities.

### 6.6 CV Management

| ID | Requirement | Status |
|---|---|---|
| FR-V01 | Populate CV content using profile information | Implemented |
| FR-V02 | Select a predefined CV template | Implemented |
| FR-V03 | Edit CV information | Tested |
| FR-V04 | Preview CV content | Implemented |
| FR-V05 | Export a CV as a PDF document | Tested |
| FR-V06 | Save CV information | Tested |
| FR-V07 | Generate job-specific AI-powered CV suggestions | Tested |
| FR-V08 | Upload an existing PDF CV | Implemented |
| FR-V09 | Validate uploaded PDF files | Implemented |
| FR-V10 | Delete an uploaded CV | Implemented |

The CV builder provides two basic template options: Classic and Modern.

Advanced design editing, automatic CV parsing and direct modification of uploaded PDF documents are outside the current scope.

### 6.7 Application Management

| ID | Requirement | Status |
|---|---|---|
| FR-A01 | Submit an internal application with a selected CV | Tested |
| FR-A02 | View personal application history | Tested |
| FR-A03 | Manage application statuses according to user permissions | Tested |
| FR-A04 | Add private application notes | Implemented |
| FR-A05 | Store and display opportunity deadlines | Implemented |
| FR-A06 | Organise and track applications by status | Tested |
| FR-A07 | Access external application websites | Implemented |
| FR-A08 | Manually confirm an external application | Implemented |
| FR-A09 | Prevent applications to closed opportunities | Implemented |
| FR-A10 | Prevent duplicate internal applications | Implemented |

Internal applications are submitted through CareerPath.

External applications are completed on the original website and manually recorded by the student. The system does not automatically submit applications to external websites.

### 6.8 Opportunity Management

| ID | Requirement | Status |
|---|---|---|
| FR-J01 | Distinguish company and external listings | Implemented |
| FR-J02 | Support internal and external application methods | Implemented |
| FR-J03 | Validate original external application URLs | Implemented |
| FR-J04 | Display listing source and application method | Implemented |
| FR-J05 | Exclude expired opportunities from active listings | Implemented |
| FR-J06 | Prevent duplicate curated external listings | Implemented |
| FR-J07 | Report invalid or inappropriate listings | Deferred |

### 6.9 Candidate Discovery and Invitations

| ID | Requirement | Status |
|---|---|---|
| FR-I01 | Discover consenting candidates | Deferred |
| FR-I02 | Send application invitations | Deferred |
| FR-I03 | Notify students about invitations | Deferred |
| FR-I04 | Accept or decline invitations | Deferred |
| FR-I05 | View invitation history | Deferred |
| FR-I06 | Prevent duplicate invitations | Deferred |
| FR-I07 | Enforce candidate discovery consent | Deferred |

These features remain potential future improvements.

The current prototype prioritises submitted applications rather than direct discovery of candidates who have not applied.

### 6.10 Administrator Management

| ID | Requirement | Status |
|---|---|---|
| FR-AD01 | Manage user accounts | Deferred |
| FR-AD02 | Moderate opportunity listings | Partial |
| FR-AD03 | Review reported listings | Deferred |
| FR-AD04 | Suspend accounts or listings | Partial |
| FR-AD05 | Manually add external opportunities | Implemented |
| FR-AD06 | Edit or remove external opportunities | Partial |
| FR-AD07 | Record an initial manual verification date | Implemented |
| FR-AD08 | Review expired opportunities | Partial |

The administrator's implemented functionality is limited to manual external listing creation and listing closure.

### 6.11 AI Service Integration

| ID | Requirement | Status |
|---|---|---|
| FR-AI01 | Generate career guidance using Gemini | Tested |
| FR-AI02 | Generate guidance using Groq | Tested |
| FR-AI03 | Use a secondary provider when the primary provider fails | Tested |
| FR-AI04 | Provide rule-based guidance when external AI is unavailable | Tested |
| FR-AI05 | Request permission before external AI processing | Implemented |
| FR-AI06 | Display the response provider and model | Tested |
| FR-AI07 | Generate guidance without modifying profile information | Implemented |
| FR-AI08 | Provide advisory warnings for AI-generated suggestions | Tested |

## 7. Non-Functional Requirements

| ID | Requirement | Description | Status |
|---|---|---|---|
| NFR-01 | Security | Password hashing, authentication and role-based access controls | Implemented |
| NFR-02 | Privacy | Restrict access to private information and CV documents | Partial |
| NFR-03 | Usability | Provide a clear interface for students and companies | Tested in prototype workflows |
| NFR-04 | Performance | Maintain acceptable response times | Not formally evaluated |
| NFR-05 | Scalability | Support future expansion of users and opportunity listings | Not formally evaluated |
| NFR-06 | Maintainability | Use modular and organised source code | Implemented |
| NFR-07 | Explainability | Provide understandable matching results | Tested |
| NFR-08 | Fairness | Reduce the use of irrelevant personal information in matching | Not formally evaluated |
| NFR-09 | Responsiveness | Support different screen sizes | Implemented |
| NFR-10 | Reliability | Provide alternative AI response mechanisms | Tested |
| NFR-11 | Testability | Support automated and manual testing | Implemented |
| NFR-12 | AI Integrity | Encourage grounded AI-generated suggestions | Implemented |
| NFR-13 | Accessibility | Provide labelled inputs and keyboard-accessible controls | Partial |

The prototype has not undergone comprehensive production security, privacy, performance or accessibility assessments.

## 8. Matching Methodology

The matching system combines structured skill analysis with natural language processing.

The final score is calculated using:

- Weighted skill alignment: 85%
- TF-IDF cosine text similarity: 15%

Required skills receive twice the weight of preferred skills with the same importance level.

Skill credit is assigned as follows:

| Skill Status | Credit |
|---|---|
| Supporting evidence | 1.0 |
| Self-reported skill | 0.7 |
| Hypothetical skill without evidence | 0.7 |
| Missing information | 0.0 |

Matching levels are defined as:

| Category | Condition |
|---|---|
| Apply Now | Score of at least 70% with no missing required skills |
| Stretch | Other scores of at least 40% |
| Not Yet | Score below 40% |

These categories are advisory and do not prevent students from applying.

## 9. AI Provider Architecture

CareerPath uses two external AI providers and a local fallback mechanism.

### Primary Provider

Google Gemini

Model: gemini-3.5-flash-lite

### Secondary Provider

Groq

Model: openai/gpt-oss-20b

### Local Fallback

A deterministic rule-based response is available when both external providers fail or external processing is not permitted.

The numerical matching score is calculated independently of the generative AI services.

The external AI prompt contains a limited skill summary, including skill names, requirement type and evidence status. It does not contain the student's full CV, contact details or supporting evidence URLs.

AI-generated suggestions require user review and do not automatically modify candidate information.

## 10. Business Rules

- Students can view and manage their own profiles and applications.
- Companies can review submitted applications for their own opportunities.
- Internal applications require an available CV.
- External applications are completed outside CareerPath.
- External application progress is manually reported by the student.
- Companies manage the status of internal applications, while eligible student withdrawals are supported.
- Supporting evidence is not treated as independent verification.
- Missing profile information does not necessarily indicate a missing skill.
- Hypothetical skills do not modify stored profiles.
- Matching results do not represent hiring probabilities.
- AI-generated suggestions must be reviewed before use.
- Uploaded CVs are stored separately from public project files.
- API keys and database credentials must not be included in version control.

## 11. Testing and Evaluation

The following testing approaches are used:

- Unit testing
- Manual API testing
- Manual end-to-end testing
- AI provider integration testing
- Static code analysis
- Frontend production build verification

### Observed Test Results

| Test Scenario | Result |
|---|---|
| Student registration and login | Passed |
| Company registration and login | Passed |
| Opportunity creation | Passed |
| Evidence-based matching | Passed |
| Skill Evidence Map | Passed |
| What-If Skill Simulator — SQL scenario | Passed |
| Profile preservation after simulation | Passed |
| Gemini AI response generation | Passed |
| Groq AI response generation | Passed |
| AI fallback mechanism | Passed |
| CV PDF generation | Passed |
| Internal application submission | Passed |
| Company applicant review | Passed |
| Submitted CV download | Passed |
| Application status update | Passed |
| ESLint verification | Passed |
| Frontend production build | Passed |

The demonstration profile initially received a matching score of 47.5%.

The hypothetical addition of SQL increased the score to 69.2%, representing a change of 21.7 percentage points.

The original student profile remained unchanged.

Additional negative testing, external listing verification, formal usability evaluation and larger-scale performance testing are not considered fully completed.

## 12. Current Limitations

- The system has been evaluated primarily using synthetic profiles and opportunities.
- External application completion cannot be independently verified.
- Skill evidence does not independently verify a candidate's expertise.
- AI-generated guidance may contain inaccurate or unsuitable suggestions.
- The CV builder supports limited template customisation.
- Existing PDF CVs are not automatically parsed.
- Large-scale performance and fairness evaluations have not been completed.
- Production deployment and comprehensive security and privacy assessments remain outside the current scope.

## 13. Future Development

Potential future improvements include:

- Automated job listing integration
- Consent-based candidate discovery
- Company-to-student application invitations
- Automatic CV information extraction
- Advanced CV customisation
- Multilingual support
- Extended administrator functionality
- Additional matching techniques
- Larger-scale matching evaluation
- International market expansion
- Production deployment