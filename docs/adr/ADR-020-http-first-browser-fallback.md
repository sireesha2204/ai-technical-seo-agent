# ADR-020: Use HTTP-First Website Observation

## Document Information

Project: AI-Powered Autonomous Technical SEO Engineer

Architecture Decision ID: ADR-020

Version: 0.1.0

Status: Proposed - Pending Review

## 1. Context

Browser rendering requires more resources than ordinary HTTP retrieval.

## 2. Considered Alternatives

Browser for every page; HTTP only; HTTP first with browser fallback.

## 3. Proposed Decision

Use HTTPX and parsers first, with Playwright when rendering is required.

## 4. Decision Rationale

Reduce resource usage while supporting JavaScript-dependent observations.

## 5. Positive Consequences

Efficient crawling and selective browser investigation.

## 6. Limitations and Trade-Offs

Requires reliable criteria for selecting rendered observations.

## 7. Implementation Requirements

- Implement the decision in the applicable development phase.
- Maintain consistency with approved architecture.
- Add applicable automated tests.
- Validate security and operational requirements.
- Update related technical documentation.
- Record implementation evidence.

## 8. Review Conditions

Evaluate browser selection accuracy using representative websites.

## 9. Approval Record

Decision owner: Pending assignment

Reviewer: Pending assignment

Approval date: Pending

## 10. Implementation Status

PLANNED

This decision is proposed architecture.
It does not establish implementation completion.

