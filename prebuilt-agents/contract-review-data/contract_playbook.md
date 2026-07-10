# Contract Negotiation Playbook

## Version 2.4 — Last Updated: January 2026

## Classification: Internal Use Only

This playbook establishes Meridian Financial Group's standard positions for contract negotiation across all vendor engagements. All deviations from approved language must be documented and escalated per the thresholds defined below.

---

## General Principles

- **Tier 1 vendors** (critical infrastructure, revenue-impacting, or handling PII+Financial data) receive the strictest contractual protections.
- **Tier 2 vendors** (important but substitutable, moderate data access) follow standard protections with limited flexibility.
- **Tier 3 vendors** (low-risk, easily replaceable, no sensitive data access) allow negotiation flexibility within defined guardrails.
- All contracts involving PII or Financial data require a signed Data Processing Agreement (DPA) prior to service commencement.
- Missing clauses are treated as **Major Deviations** for Tier 1 and **Minor Deviations** for Tier 2/3.

---

### 1. Liability Cap

**Purpose:** Ensure Meridian's maximum recoverable damages are proportional to the risk the vendor relationship creates.

**Approved Language:**
> Vendor's aggregate liability under this Agreement shall not exceed an amount equal to [X] months of fees paid or payable by Client during the twelve (12) month period immediately preceding the event giving rise to the claim.

**Acceptable Range:**
- Tier 1: 24 months of fees (minimum 18 months)
- Tier 2: 18 months of fees (minimum 12 months)
- Tier 3: 12 months of fees (minimum 6 months)

**Red-Line Threshold:** Below 12 months for any tier; below 18 months for Tier 1.

**Escalation:**
- VP Legal approval required if below 18 months for Tier 1
- General Counsel approval required if below 12 months for any tier
- Any fixed-dollar cap (rather than fee-based) requires VP Legal review

**Notes:** Liability caps should never apply to data breach indemnification for Tier 1 vendors handling PII. Ensure carve-out language is included separately.

---

### 2. Indemnification

**Purpose:** Protect Meridian from third-party claims arising from vendor actions, with special emphasis on data breach exposure.

**Approved Language:**
> Vendor shall defend, indemnify, and hold harmless Client from and against all losses, damages, liabilities, costs, and expenses (including reasonable attorneys' fees) arising from: (a) Vendor's breach of data protection obligations; (b) infringement of third-party intellectual property rights; (c) Vendor's negligence or willful misconduct.

**Standards by Tier:**
- Tier 1 (PII/Financial access): Data breach indemnification must be **uncapped** and carved out from the general liability cap
- Tier 2 (PII access): Data breach indemnification should be uncapped; negotiate aggressively
- Tier 3: Subject to general liability cap is acceptable

**Red-Line Threshold:** Any Tier 1 contract where data breach indemnification is subject to the liability cap.

**Escalation:** VP Legal for any Tier 1 contract without uncapped data breach indemnification.

**Notes:** "Direct damages only" limitations on indemnification are unacceptable for Tier 1 vendors — this excludes regulatory fines, legal fees, and notification costs.

---

### 3. Data Processing

**Purpose:** Define the scope, purpose, and safeguards for vendor processing of Meridian's data.

**Approved Language:**
> Vendor shall process Personal Data solely for the purposes enumerated in [Schedule/Exhibit X] and in accordance with Client's documented instructions. Vendor shall implement appropriate technical and organizational measures to ensure a level of security appropriate to the risk, including as applicable: (a) pseudonymization and encryption; (b) ongoing confidentiality, integrity, availability, and resilience; (c) ability to restore availability in a timely manner; (d) regular testing of security measures.

**Required Elements:**
- Explicit enumeration of approved processing purposes
- Data minimization obligation
- Geographic restriction on processing location (if applicable)
- Reference to security measures schedule
- Prohibition on processing for vendor's own purposes

**Red-Line Threshold:** Any contract lacking a Data Processing Agreement for vendors with PII or Financial data access.

**Escalation:** DPO notification required for any vendor processing PII without a signed DPA.

---

### 4. IP Ownership

**Purpose:** Ensure Meridian retains ownership of custom work product while respecting vendor pre-existing IP.

**Approved Language:**
> All work product, deliverables, and outputs created by Vendor specifically for Client under this Agreement shall be the exclusive property of Client ("Client IP"). Vendor hereby assigns all right, title, and interest in Client IP. Vendor retains ownership of its pre-existing intellectual property ("Vendor IP") and grants Client a perpetual, irrevocable, non-exclusive license to use Vendor IP embedded in deliverables.

**Standards:**
- Client owns all custom work product — non-negotiable
- Vendor retains pre-existing IP with perpetual license to Client
- Vendor may NOT use Client data to train models or develop products without explicit written consent
- Any joint IP provisions require General Counsel approval

**Red-Line Threshold:** Any clause granting vendor ownership of work product created with Client data.

**Escalation:** General Counsel for any joint IP or shared ownership arrangements.

---

### 5. Termination

**Purpose:** Ensure Meridian can exit vendor relationships efficiently, especially in response to data security incidents.

**Approved Language:**
> Client may terminate this Agreement: (a) for material breach upon [X] days' written notice if such breach remains uncured; (b) immediately upon written notice if Vendor suffers a data breach affecting Client data; (c) for convenience upon [Y] days' written notice.

**Cure Periods:**
- Tier 1: 30 days for material breach; immediate for data breach
- Tier 2: 45 days for material breach; 14 days for data breach
- Tier 3: 60 days for material breach; 30 days for data breach

**Convenience Termination:**
- 90 days' notice standard for all tiers
- Early termination fees should not exceed 25% of remaining contract value
- No early termination fee for contracts in final 12 months

**Red-Line Threshold:** Early termination fees exceeding 50% of remaining value; no immediate termination right for data breaches on Tier 1 contracts.

**Escalation:** VP Legal for early termination fees above 25%; CFO for fees above 50%.

---

### 6. Force Majeure

**Purpose:** Allocate risk for unforeseeable events while ensuring data protection obligations are not excused.

**Approved Language:**
> Neither party shall be liable for delays or failure to perform caused by events beyond reasonable control, including natural disasters, government actions, and pandemics. Force majeure shall not excuse: (a) any obligation relating to the protection, security, or confidentiality of data; (b) payment obligations; (c) failure of Vendor's own infrastructure, systems, or suppliers.

**Critical Exclusions (non-negotiable):**
- Cyberattacks must NOT be included in force majeure for data processing vendors
- Vendor infrastructure failures must be excluded
- Data protection obligations continue regardless of force majeure

**Red-Line Threshold:** Any force majeure clause that excuses data protection obligations or includes cyberattacks for data processing vendors.

**Escalation:** VP Legal for any non-standard force majeure carve-outs.

---

### 7. Confidentiality

**Purpose:** Protect Meridian's proprietary and sensitive information throughout and beyond the vendor relationship.

**Approved Language:**
> Each party shall hold the other party's Confidential Information in strict confidence, using at least the same degree of care as it uses for its own confidential information, but no less than reasonable care. Confidential Information shall be protected for the term of this Agreement and for [X] years thereafter.

**Survival Periods:**
- General confidential information: 5 years minimum post-termination
- PII and financial data: Perpetual protection preferred; 7 years minimum
- Trade secrets: Perpetual protection

**Red-Line Threshold:** Survival period below 5 years for any contract; below 7 years for contracts involving PII or financial data.

**Escalation:** VP Legal for survival periods below 5 years.

---

### 8. SLA/Uptime

**Purpose:** Establish measurable performance standards with meaningful remedies for non-compliance.

**Approved Language:**
> Vendor guarantees [X]% monthly uptime for the services, measured exclusive of scheduled maintenance windows not to exceed [Y] hours per month. Service credits shall be calculated as follows: [credit schedule].

**Uptime Standards:**
- Tier 1 critical infrastructure: 99.9% minimum
- Tier 2 business services: 99.5% minimum
- Tier 3 non-critical services: 99.0% minimum

**Service Credits:**
- Standard: 10% of monthly fees per 0.1% below SLA target
- Minimum acceptable: 5% per 0.1% below target
- Maintenance windows: Maximum 4 hours/month for Tier 1; 8 hours/month for Tier 2/3

**Red-Line Threshold:** Below 99.5% for Tier 1; no service credit provision for any tier.

**Escalation:** VP Technology for SLA below Tier standard; VP Legal for missing service credits.

---

### 9. Audit Rights

**Purpose:** Enable Meridian to verify vendor compliance with contractual, security, and regulatory obligations.

**Approved Language:**
> Client shall have the right to audit Vendor's compliance with this Agreement at any time upon reasonable notice. Audits may include inspection of facilities, systems, records, and interviews with relevant personnel. For-cause audits triggered by a security incident or compliance concern shall be at Vendor's expense.

**Standards by Tier:**
- Tier 1: Unlimited audit rights; all processing locations; vendor-funded for-cause audits
- Tier 2: Minimum annual audit right; all processing locations; shared cost for routine audits
- Tier 3: Annual SOC 2 report plus right to audit for cause

**Critical Requirements:**
- Audit rights must cover ALL processing locations, including offshore facilities
- Third-party audit reports alone are insufficient for Tier 1 vendors
- For-cause audits must be available without advance notice for Tier 1

**Red-Line Threshold:** No audit access to any processing location handling Meridian data.

**Escalation:** CISO and VP Legal for any vendor refusing audit access to processing locations.

---

### 10. Sub-processor

**Purpose:** Maintain visibility and control over the chain of entities processing Meridian's data.

**Approved Language:**
> Vendor shall not engage any sub-processor without Client's prior written [consent/notification]. Vendor shall maintain a current list of sub-processors and provide updates at least [X] days before any change. Each sub-processor shall be bound by data protection obligations no less protective than those in this Agreement.

**Standards by Tier:**
- Tier 1: Prior written consent required; 45 days advance notice; Client veto right
- Tier 2: 30 days advance notice required; Client objection right within 14 days
- Tier 3: Notification within 30 days of engagement; maintained sub-processor list

**Critical Requirements:**
- Sub-processors must maintain equivalent security certifications (SOC 2, ISO 27001)
- Vendor remains fully liable for sub-processor actions
- Data flow to sub-processors in new jurisdictions requires DPO review

**Red-Line Threshold:** No notification requirement for sub-processor changes; vendor can engage sub-processors with PII access without any Client input.

**Escalation:** DPO and VP Legal for sub-processors in non-adequate jurisdictions (per GDPR adequacy decisions).

---

### 11. Data Breach Notification

**Purpose:** Ensure timely notification of data incidents to enable Meridian's own regulatory and customer notification obligations.

**Approved Language:**
> Vendor shall notify Client without undue delay, and in no event later than [X] hours, upon becoming aware of any actual or reasonably suspected breach of security affecting Client data. Notification shall include: (a) nature and scope of the breach; (b) categories and approximate number of records affected; (c) likely consequences; (d) measures taken or proposed to address the breach.

**Notification Timelines:**
- Tier 1: 48 hours maximum (24 hours preferred)
- Tier 2: 72 hours maximum (48 hours preferred)
- Tier 3: 72 hours maximum

**Required Elements in Notification:**
- Nature and scope of incident
- Categories and volume of data affected
- Immediate remediation steps taken
- Designated incident response contact
- Timeline for full incident report (5 business days maximum)

**Red-Line Threshold:** Notification window exceeding 72 hours for any tier; exceeding 48 hours for Tier 1.

**Escalation:** CISO for any vendor seeking notification windows beyond 72 hours.

---

### 12. Insurance

**Purpose:** Ensure vendors maintain adequate insurance to cover potential losses from their services.

**Approved Language:**
> Vendor shall maintain throughout the term of this Agreement: (a) commercial general liability insurance of not less than $[X] per occurrence; (b) professional liability / errors and omissions insurance of not less than $[Y] per occurrence; (c) cyber liability insurance of not less than $[Z] per occurrence, including coverage for data breaches, network security failures, and privacy violations.

**Minimum Coverage:**
- Tier 1 (PII/Financial): CGL $5M; Professional $10M; Cyber $10M per occurrence
- Tier 2 (PII): CGL $2M; Professional $5M; Cyber $5M per occurrence
- Tier 3: CGL $1M; Professional $2M; Cyber $2M per occurrence

**Additional Requirements:**
- Certificates of insurance must be provided annually
- Meridian must be named as additional insured on CGL policy
- 30 days advance notice of policy cancellation or material change

**Red-Line Threshold:** No specified insurance requirements; coverage below 50% of standard minimums.

**Escalation:** VP Legal and Risk Management for coverage below standard minimums.

---

### 13. Non-Solicitation

**Purpose:** Protect key personnel relationships during and after vendor engagements.

**Approved Language:**
> During the term of this Agreement and for twelve (12) months following its termination or expiration, neither party shall, directly or indirectly, solicit for employment or hire any employee of the other party who was materially involved in the performance of services under this Agreement.

**Standards:**
- 12-month mutual non-solicitation is standard and acceptable
- 18-month periods may be acceptable but face enforceability challenges in certain jurisdictions (notably California)
- Non-compete provisions against vendor employees are generally unacceptable

**Escalation:** VP HR and VP Legal for non-solicitation periods exceeding 18 months.

---

### 14. Governing Law

**Purpose:** Establish predictable legal framework and dispute resolution mechanism.

**Approved Language:**
> This Agreement shall be governed by and construed in accordance with the laws of the State of [X], without regard to conflict of laws principles. Any dispute arising under this Agreement shall be resolved [in the state or federal courts / by binding arbitration] located in [venue].

**Standards:**
- Preferred governing law: New York or Delaware (Client's principal jurisdictions)
- EU operations: Irish or German law acceptable for GDPR-governed contracts
- Dispute resolution: Litigation preferred for contracts above $500K ACV; arbitration acceptable below $500K

**Red-Line Threshold:** Governing law of a non-US, non-EU jurisdiction for material contracts; mandatory arbitration for contracts above $1M ACV.

**Escalation:** General Counsel for governing law outside preferred jurisdictions; VP Legal for arbitration on contracts above $500K.

---

### 15. AI Transparency

**Purpose:** Ensure visibility into vendor use of AI/ML systems that process Meridian's data or influence service delivery.

**Approved Language:**
> Vendor shall disclose to Client, in writing, any use of artificial intelligence, machine learning, or automated decision-making systems in the performance of services under this Agreement. Disclosure shall include: (a) the nature and purpose of AI/ML systems; (b) categories of data used for training; (c) data sources, including whether Client data is used for training; (d) measures taken to ensure accuracy, fairness, and transparency of AI outputs; (e) human oversight mechanisms.

**Required Elements:**
- Full disclosure of AI/ML use in service delivery
- Prohibition on using Client data for model training without explicit consent
- Right to request explanation of automated decisions affecting Client
- Vendor obligation to conduct bias and fairness assessments
- Notification requirement before introducing new AI/ML capabilities
- Compliance with emerging AI regulations (EU AI Act, state-level AI laws)

**Standards by Tier:**
- Tier 1: Full disclosure required; DPIA for AI processing PII; annual AI audit right
- Tier 2: Disclosure required; notification before introducing AI features
- Tier 3: Disclosure required upon request

**Red-Line Threshold:** Missing AI transparency clause for any vendor using AI/ML to process Client data. This is an emerging regulatory requirement — all new contracts and renewals must include this clause.

**Escalation:** DPO and VP Legal for vendors refusing AI transparency provisions; CISO for vendors using undisclosed AI on Client data.

**Regulatory Context:** The EU AI Act, various US state AI laws (Colorado, Illinois, Connecticut), and SEC guidance on AI in financial services all trend toward mandatory disclosure. Proactive inclusion protects Meridian from future compliance gaps.

---

## Escalation Matrix

| Deviation Level | Tier 1 | Tier 2 | Tier 3 |
|----------------|--------|--------|--------|
| Minor Deviation | VP Legal notified | Documented in file | Documented in file |
| Major Deviation | VP Legal approval required | VP Legal notified | Documented + manager review |
| Missing Clause (data-related) | VP Legal + DPO approval | VP Legal notified | Risk assessment required |
| Red-Line Threshold | General Counsel approval | VP Legal approval | VP Legal notified |

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2023-01-15 | Legal Department | Initial playbook |
| 1.5 | 2023-07-01 | Sarah Chen | Added Tier framework; updated insurance minimums |
| 2.0 | 2024-03-15 | Legal Department | Added AI Transparency clause; GDPR alignment updates |
| 2.2 | 2024-09-01 | David Park | Updated escalation matrix; added force majeure exclusions |
| 2.3 | 2025-06-15 | Sarah Chen | Revised indemnification standards; added regulatory context |
| 2.4 | 2026-01-10 | Legal Department | AI Transparency expanded for EU AI Act; updated insurance minimums |
