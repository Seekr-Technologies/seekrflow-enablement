# US State Privacy Law Comparison Matrix

## Updated: January 2026

## For Vendor Contract & DPA Compliance

---

### Overview

As of January 2026, more than 15 US states have enacted comprehensive consumer privacy laws. While no federal privacy law has passed, this patchwork of state legislation creates a complex compliance landscape for organizations that process personal data across state lines. For vendor contract management and data processing agreement (DPA) compliance, procurement and legal teams must understand the variations in processor obligations, data protection assessment requirements, consumer rights, and enforcement mechanisms across jurisdictions.

Each state law imposes obligations on both **controllers** (organizations that determine the purposes and means of processing) and **processors** (vendors that process personal data on behalf of controllers). Contracts between controllers and processors must address the specific requirements of every state law that applies to the personal data being processed.

The general trend is toward convergence on the Virginia VCDPA model, with California remaining an outlier due to its broader scope, private right of action for data breaches, and the expanded requirements introduced by the CPRA in 2023. Maryland's MODPA (effective October 2025) is notable for introducing stricter data minimization requirements that may influence future legislation.

---

### State Privacy Law Summary Table

| State | Law | Effective | DPA Required | Processor Obligations | Max Penalty per Violation | Private Right of Action | Cure Period |
|-------|-----|-----------|-------------|----------------------|--------------------------|------------------------|-------------|
| California | CCPA/CPRA | Jan 2020 / Jan 2023 | Yes (CPRA) | Detailed (§ 1798.100 et seq.) | $2,500 std / $7,500 intentional | Yes (data breaches only) | 30 days (expired Jan 2023 under CPRA) |
| Virginia | VCDPA | Jan 2023 | Yes | Moderate | $7,500 | No | 30 days |
| Colorado | CPA | Jul 2023 | Yes | Detailed | $20,000 | No | 60 days (expired Jan 2025) |
| Connecticut | CTDPA | Jul 2023 | Yes | Moderate | $5,000 | No | 60 days (expired Dec 2024) |
| Utah | UCPA | Dec 2023 | Yes | Limited | $7,500 | No | 30 days |
| Oregon | OCPA | Jul 2024 | Yes | Detailed | $7,500 | No | 30 days (expired Jan 2026) |
| Texas | TDPSA | Jul 2024 | Yes | Moderate | $7,500 | No | 30 days |
| Montana | MCDPA | Oct 2024 | Yes | Moderate | $7,500 | No | 60 days |
| Iowa | ICDPA | Jan 2025 | Yes | Limited | Per AG enforcement action | No | 90 days |
| Delaware | DPDPA | Jan 2025 | Yes | Moderate | $10,000 | No | 60 days (expires Dec 2025) |
| New Hampshire | NHPA | Jan 2025 | Yes | Moderate | Per AG enforcement action | No | 60 days |
| New Jersey | NJDPA | Jan 2025 | Yes | Moderate | $10,000 | No | 30 days |
| Tennessee | TIPA | Jul 2025 | Yes | Moderate | $7,500 | No | 60 days |
| Maryland | MODPA | Oct 2025 | Yes | Detailed | $10,000 | No | 60 days (expires Apr 2027) |
| Indiana | INCDPA | Jan 2026 | Yes | Moderate | $7,500 | No | 30 days |

---

### Key DPA Requirements by State

All 15 states require a written contract between the controller and processor that governs the processor's data processing activities. The following elements are required across most or all jurisdictions:

**Universal DPA requirements (all states):**
- Clear instructions for processing personal data
- Nature and purpose of the processing
- Type of data subject to processing and categories of personal data
- Duration of processing
- Rights and obligations of both parties
- Duty of confidentiality for persons processing the data

**California-specific (CPRA) additional requirements:**
- Processor must certify understanding of CPRA restrictions
- Controller has the right to take reasonable steps to ensure processor compliance
- Processor must notify controller if it can no longer meet its CPRA obligations
- Contract must prohibit selling or sharing personal information received from the controller
- Contract must prohibit retention, use, or disclosure of personal information outside the direct business relationship
- Contract must require the processor to comply with CPRA and provide the same level of privacy protection as required by the Act
- Processor must allow the controller to monitor compliance through measures including ongoing manual reviews and automated scans, as well as regular assessments, audits, or other technical and operational testing

**Colorado-specific additional requirements:**
- Processor must cooperate with controller in responding to consumer rights requests
- Processor must make available to the controller all information in its possession necessary to demonstrate compliance
- Processor must allow and cooperate with reasonable assessments by the controller or the controller's designated assessor
- If the processor engages a subprocessor, the processor must enter into a written contract with the subprocessor that requires the subprocessor to meet the processor's obligations under the CPA

**Maryland-specific (MODPA) additional requirements:**
- Strict data minimization — processors may only process data that is "reasonably necessary and proportionate" to the specified purpose
- Prohibition on processing sensitive data without consent (narrower than other states)
- Enhanced requirements for data protection assessments involving targeted advertising and profiling
- Controller must conduct and document a data protection assessment before processing that presents a heightened risk of harm to consumers

**Oregon-specific (OCPA) additional requirements:**
- Processors must provide a clear and meaningful privacy notice
- Data protection assessments required for processing that presents a heightened risk of harm
- Enhanced protections for children's data (under 13)

---

### Processor vs Controller Obligations

Understanding the distinction between processor and controller obligations is critical for vendor contract structuring. The following table summarizes which obligations fall on the processor (vendor) versus the controller (deploying organization) under the majority model:

| Obligation | Controller | Processor | Notes |
|-----------|-----------|----------|-------|
| Determine purposes and means of processing | Yes | No | Core definitional element |
| Provide privacy notice to consumers | Yes | No | Controller-facing obligation |
| Respond to consumer rights requests | Yes | Assist | Processor must assist; controller responds |
| Conduct data protection assessments | Yes | Cooperate | Processor provides info; controller conducts |
| Implement reasonable security measures | Yes | Yes | Both parties independently obligated |
| Limit processing to controller instructions | N/A | Yes | Processor may not exceed authorized scope |
| Maintain confidentiality | Yes | Yes | Covers all personnel with access |
| Engage subprocessors | N/A | With consent | Most states require controller consent for subs |
| Delete or return data upon request | N/A | Yes | At end of services or upon controller direction |
| Cooperate with regulatory inquiries | Yes | Yes | Both must cooperate with state AG |
| Maintain records of processing activities | Varies | Varies | California most prescriptive |

**Key distinctions across states:**

- **California** is the only state that imposes direct statutory obligations on "service providers" and "contractors" (its equivalents to processors) that go beyond the contractual relationship. A California processor has independent statutory duties, not merely contractual ones.
- **Virginia, Colorado, Connecticut, and the majority model** impose processor obligations primarily through the required contract. The processor's obligations arise from the DPA, not from the statute directly.
- **Utah** has the most limited processor obligations — the UCPA imposes minimal requirements beyond a basic processing agreement.
- **Maryland** imposes the strictest data minimization requirements on both controllers and processors.

---

### Sensitive Data Definitions and Consent Requirements

The definition of "sensitive data" varies across states, which directly affects DPA drafting:

| Category | CA | VA | CO | CT | UT | OR | TX | MT | IA | DE | NH | NJ | TN | MD | IN |
|----------|----|----|----|----|----|----|----|----|----|----|----|----|----|----|------|
| Racial/ethnic origin | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Religious beliefs | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Health data | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Biometric data | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Geolocation (precise) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Sexual orientation | Yes | Yes | Yes | Yes | No | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Citizenship/immigration | Yes | Yes | Yes | Yes | No | Yes | Yes | Yes | No | Yes | Yes | Yes | Yes | Yes | Yes |
| Genetic data | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Children's data | Yes | Yes | Yes | Yes | No | Yes | Yes | Yes | No | Yes | Yes | Yes | Yes | Yes | Yes |

**Consent requirements for sensitive data processing:**
- All 15 states require opt-in consent before processing sensitive data.
- California requires explicit consent for "sensitive personal information" but also provides a right to limit use and disclosure (opt-out).
- Utah only requires opt-in consent for a narrower set of sensitive categories.
- Maryland prohibits processing certain sensitive data categories entirely, regardless of consent, if not "reasonably necessary."

---

### Consumer Rights Comparison

Vendor contracts must account for the processor's obligation to assist controllers in responding to consumer rights requests. The following rights are recognized across states:

| Right | CA | VA | CO | CT | UT | OR | TX | MT | IA | DE | NH | NJ | TN | MD | IN |
|-------|----|----|----|----|----|----|----|----|----|----|----|----|----|----|------|
| Access | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Deletion | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Correction | Yes | Yes | Yes | Yes | No | Yes | Yes | Yes | No | Yes | Yes | Yes | Yes | Yes | Yes |
| Portability | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Opt-out of sale | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Opt-out of targeted ads | Yes | Yes | Yes | Yes | No | Yes | Yes | Yes | No | Yes | Yes | Yes | Yes | Yes | Yes |
| Opt-out of profiling | Yes | Yes | Yes | Yes | No | Yes | Yes | Yes | No | Yes | Yes | Yes | Yes | Yes | Yes |
| Appeal | No | Yes | Yes | Yes | No | Yes | Yes | Yes | No | Yes | Yes | Yes | Yes | Yes | Yes |
| Right to know (categories) | Yes | No | No | No | No | No | No | No | No | No | No | No | No | No | No |
| Limit use of sensitive data | Yes | No | No | No | No | No | No | No | No | No | No | No | No | No | No |

---

### Enforcement and Regulatory Landscape

**Enforcement authority:**
- All 15 states vest enforcement authority exclusively in the state Attorney General, except California, which has a dedicated enforcement agency — the California Privacy Protection Agency (CPPA).
- No state other than California grants consumers a general private right of action for privacy violations. California's private right of action is limited to data breaches involving unencrypted or unredacted personal information (Cal. Civ. Code § 1798.150).

**Cure periods:**
- Several states included cure periods (30-90 days) that sunset over time. As of January 2026, cure periods have expired or will expire soon in California, Colorado, Connecticut, and Oregon.
- Iowa's 90-day cure period is the longest and does not sunset.
- States without a cure period effectively allow the AG to bring enforcement actions immediately upon violation.

**Regulatory trends to monitor:**
- The Federal Trade Commission continues to bring enforcement actions under Section 5 of the FTC Act for deceptive or unfair data practices, which complements state law enforcement.
- Several additional states (e.g., Kentucky, Nebraska, Minnesota, Rhode Island, Vermont) have enacted or are considering comprehensive privacy legislation — procurement teams should monitor for new laws taking effect in 2026-2027.
- The American Data Privacy and Protection Act (ADPPA) has not passed Congress as of January 2026, but remains a possibility that could preempt portions of state law.

---

### Contract Implications and Recommendations

Based on the matrix of state laws above, the following contract provisions are recommended for any vendor processing personal data on behalf of the organization:

**1. Universal DPA requirement:**
Every vendor that processes personal data needs a DPA. This is not optional — all 15 states require a written contract governing the processing relationship.

**2. Most-restrictive-state alignment:**
DPA terms must align with the most restrictive applicable state law. In practice, this generally means drafting to California CPRA standards (for the broadest processor obligations) and Maryland MODPA standards (for the strictest data minimization requirements).

**3. Sub-processor flow-down provisions:**
- Sub-processor chains require flow-down provisions ensuring that each sub-processor is bound by obligations no less protective than those in the primary DPA.
- The controller must have the right to approve or reject sub-processors.
- The processor must maintain a current list of sub-processors and notify the controller of changes.

**4. Data minimization and purpose limitation:**
- Specify the categories of personal data to be processed and the specific purposes for processing.
- Prohibit the processor from processing personal data for any purpose beyond the controller's documented instructions.
- Under Maryland's MODPA, this must meet the "reasonably necessary and proportionate" standard.

**5. Consumer rights request procedures:**
- Establish a defined process for the processor to assist the controller in responding to consumer rights requests within each state's required timeframe (typically 45 days, extendable to 90 days).
- Specify the processor's response time for assistance (recommend no more than 10 business days).

**6. Data protection assessment cooperation:**
- Require the processor to cooperate with and provide information for the controller's data protection assessments.
- Colorado, Connecticut, Oregon, Maryland, and several other states require assessments for processing that presents a heightened risk of harm (targeted advertising, profiling, processing sensitive data, selling personal data).

**7. Security measures and breach notification:**
- Require the processor to implement and maintain reasonable administrative, technical, and physical security measures.
- Include a breach notification timeline — recommend 48-72 hours from the processor's discovery of a breach to notification of the controller, to allow the controller to meet state-specific notification deadlines (which range from 30-60 days from discovery in most states).

**8. Data retention and deletion:**
- Specify retention periods for each category of personal data.
- Require the processor to delete or return all personal data upon termination of the agreement or upon the controller's instruction.
- Require the processor to certify deletion in writing.

**9. Audit rights:**
- Include the right to audit the processor's compliance with DPA obligations.
- California specifically requires the controller to be able to take "reasonable and appropriate steps" to ensure compliance, including through assessments, audits, or other technical and operational testing at least once every 12 months.

**10. Cross-border transfer provisions:**
- While US state privacy laws do not have GDPR-style cross-border transfer restrictions, contracts should specify where personal data will be processed and stored.
- If the organization also processes data subject to the GDPR or other international privacy laws, the DPA should include international transfer mechanisms (SCCs, BCRs).

---

### Appendix: State Law Citation Reference

| State | Citation |
|-------|----------|
| California | Cal. Civ. Code §§ 1798.100-1798.199.100 (CCPA as amended by CPRA) |
| Virginia | Va. Code Ann. §§ 59.1-575 to 59.1-585 |
| Colorado | Colo. Rev. Stat. §§ 6-1-1301 to 6-1-1313 |
| Connecticut | Conn. Gen. Stat. §§ 42-515 to 42-525 |
| Utah | Utah Code Ann. §§ 13-61-101 to 13-61-404 |
| Oregon | Or. Rev. Stat. §§ 646A.570 to 646A.604 |
| Texas | Tex. Bus. & Com. Code §§ 541.001-541.205 |
| Montana | Mont. Code Ann. §§ 30-14-2801 to 30-14-2817 |
| Iowa | Iowa Code §§ 715D.1-715D.11 |
| Delaware | Del. Code Ann. tit. 6, §§ 12D-101 to 12D-115 |
| New Hampshire | N.H. Rev. Stat. Ann. §§ 507-H:1 to 507-H:16 |
| New Jersey | N.J. Stat. Ann. §§ 56:8-166 to 56:8-188 |
| Tennessee | Tenn. Code Ann. §§ 47-18-3201 to 47-18-3213 |
| Maryland | Md. Code Ann., Com. Law §§ 14-4601 to 14-4616 |
| Indiana | Ind. Code §§ 24-15-1-1 to 24-15-9-3 |

---

*This matrix is intended as a reference guide for legal and procurement teams managing vendor privacy compliance across US jurisdictions. It does not constitute legal advice. State privacy laws are subject to amendment, and regulatory guidance continues to evolve. Organizations should consult qualified legal counsel for jurisdiction-specific compliance assessments.*
