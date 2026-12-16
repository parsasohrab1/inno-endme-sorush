# Software Requirements — EndoMind 360
## Architecture
React/TypeScript SPA -> FastAPI REST API -> service/data layer -> synthetic fixtures for MVP. PostgreSQL and FHIR integration are future extensions.
## Functional requirements
FR1 nine-module dashboard; FR2 list and select fictional patients; FR3 show endocrine labs with units/dates/ranges; FR4 glucose time-series summaries; FR5 structured thyroid follow-up; FR6 weight/BMI/metabolic trends; FR7 hormone observations; FR8 curated clinical knowledge workspace scaffold; FR9 aggregated synthetic clinic metrics; FR10 API health/version.
## Non-functional requirements
Responsive and accessible UI; validated API inputs; no real patient data in fixtures; no sensitive payload logging; automated tests; configurable CORS; clinician oversight; production identity, RBAC, encryption, audit, backup and incident response are release blockers.
## API
GET /api/health, /api/modules, /api/patients, /api/patients/{id}, /api/patients/{id}/labs, /glucose, /thyroid, /metabolic, /hormones, /api/analytics/overview.
## Security
MVP has no production authentication and must not be exposed publicly or used with real patient information. Before a pilot implement OIDC/MFA, least-privilege RBAC, tenant isolation, encryption in transit/at rest, secrets management, immutable audit logs, retention/deletion policy, backups and penetration testing.
