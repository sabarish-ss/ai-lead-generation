---
title: AI SDR - Lead Engagement Agent
aliases:
  - AI Sales Development Representative
  - Lead Engagement Agent
tags:
  - ai-sdr
  - lead-engagement
  - sales
  - agentic-ai
  - hackathon
status: draft
---

# AI SDR - Lead Engagement Agent

> [!abstract] One-line definition
> An agentic AI SDR engages known inbound and outbound prospects, conducts approved two-way outreach, understands replies, qualifies buying intent using evidence, and hands active opportunities to a human salesperson with complete context.

## 1. What we are building

We are building **only the AI SDR challenge**. We are not building the RFP Agent.

The AI SDR works before an Account Executive closes a sale. It helps the sales team respond faster, engage more prospects consistently, identify genuine opportunities, and avoid wasting human time on contacts who are not ready or relevant.

The agent operates in two motions:

1. **Inbound engagement:** responds to people who have already shown interest through a website enquiry, event, webinar, advertisement, or similar source.
2. **Outbound engagement:** contacts an approved cohort of potential buyers using a controlled, personalised sequence.

Both motions converge when a prospect replies. The AI SDR interprets the reply, extracts qualification evidence, decides the next action, and updates the sales workflow.

> [!important] Core outcome
> The objective is not to send more emails. The objective is to create **more sales-ready, evidence-backed opportunities** while preserving human control.

## 2. Where the AI SDR begins and ends

### It begins with

- An inbound lead from an approved source; or
- An approved outbound target cohort and account list.

### It ends with one of four outcomes

| Outcome | Meaning | Agent action |
|---|---|---|
| **Qualified opportunity** | The reply contains sufficient buying evidence | Alert the Account Executive and create or update the CRM opportunity |
| **Partially qualified** | Interest exists, but important evidence is missing | Ask one focused follow-up or assign a human SDR task |
| **Nurture / not now** | Relevant prospect, but no active buying window | Record the reason and schedule an approved future touch |
| **Suppressed** | Not interested, wrong audience, or opted out | Stop outreach and record the suppression reason |

### It does not

- Discover or scrape unrestricted contact lists.
- Replace the Account Executive who owns the opportunity and closes the deal.
- Negotiate pricing, legal terms, SLAs, or commercial commitments.
- Invent product capabilities, customer facts, or qualification evidence.
- Continue contacting a person after an unsubscribe or clear rejection.
- Treat email generation alone as an agentic workflow.
- Build or answer RFPs.

## 3. The business problem

Sales teams commonly lose opportunities because:

- Inbound leads wait too long for a relevant response.
- Webinar, event, and advertising leads receive generic follow-ups.
- Human SDRs spend time enriching records and asking repetitive questions.
- Outbound campaigns are insufficiently personalised.
- Replies remain buried in inboxes or are classified inconsistently.
- Account Executives receive leads without evidence, context, or a recommended action.
- Opt-outs, duplicate outreach, and existing opportunities are not handled consistently.

The AI SDR addresses this by combining fast response, contextual communication, structured qualification, reliable routing, and auditable actions.

## 4. Primary users and actors

| Actor | Responsibility |
|---|---|
| **Prospect** | Responds to the outreach and provides buying signals |
| **AI SDR** | Enriches, engages, interprets, qualifies, decides, acts, and records |
| **Human SDR** | Reviews ambiguous cases and handles conversations requiring judgement |
| **Account Executive (AE)** | Owns qualified opportunities and advances the commercial sale |
| **Sales Operations** | Defines ICP rules, qualification thresholds, routing, send limits, and governance |

## 5. The complete lead-engagement flow

```mermaid
flowchart LR
    A[Inbound lead or approved outbound cohort] --> B[Validate source, consent and contact hygiene]
    B --> C[Enrich from CRM and approved enrichment source]
    C --> D{ICP fit?}
    D -->|No| E[Nurture or close with reason]
    D -->|Yes| F[Select contextual workflow and approved message]
    F --> G[Human approval for first send of a new sequence]
    G --> H[Send and wait]
    H --> I{Reply received?}
    I -->|No| J[Advance approved cadence or stop at send cap]
    J --> H
    I -->|Yes| K[Stop sequence immediately]
    K --> L[Classify intent and extract BANT evidence]
    L --> M[Evaluate confidence and missing information]
    M --> N{Decision}
    N -->|Qualified| O[Create or update opportunity and alert AE]
    N -->|Partial| P[Ask one focused question or task human SDR]
    N -->|Not now| Q[Record reason and nurture date]
    N -->|No / opt-out| R[Suppress and stop contact]
    N -->|Ambiguous| S[Escalate with full context]
```

## 6. Inbound engagement motion

### Supported sources

- Website contact or enquiry form
- Webinar attendee or registrant
- Event lead list
- Google or LinkedIn advertisement form-fill

### Inbound steps

1. **Capture the lead**
   - Store source, timestamp, product or topic, campaign, and supplied contact information.
   - Validate required fields instead of silently accepting incomplete records.

2. **Check identity and duplicates**
   - Match the person and account against the CRM.
   - Detect existing contacts, open opportunities, ownership, and active sequences.
   - Do not create duplicate outreach when an AE already owns an active opportunity.

3. **Enrich the lead**
   - Use Apollo or a synthetic/mock enrichment service for the prototype.
   - Add company, geography, industry, employee size, role, and seniority.
   - Store the source and timestamp for every enriched attribute.

4. **Evaluate ICP fit**
   - Compare the lead with the relevant product's ICP rules.
   - Show which rules passed, failed, or could not be evaluated.
   - Route non-ICP leads to nurture or closure with an explicit reason.

5. **Choose a source-aware response**
   - Website enquiry: acknowledge the request and ask targeted qualification questions.
   - Webinar or event: refer to the session and connect it to a relevant business problem.
   - Advertisement response: refer to the specific asset, topic, or offer.

6. **Send, observe, and continue**
   - Send through a test inbox or simulate the send during the hackathon.
   - Wait for a reply; do not fabricate one.
   - When a reply arrives, stop any active sequence and enter the common qualification flow.

## 7. Outbound engagement motion

### Outbound input

An operator supplies an approved cohort definition, for example:

> Heads of Compliance at GCC banks for an AI-powered AML thought-leadership campaign.

The cohort should specify:

- Target accounts or account criteria
- Geography
- Institution type
- Buyer roles and seniority
- Relevant product or business theme
- Exclusions and suppression rules
- Approved communication channel

### Outbound steps

1. Build the cohort from approved or synthetic data.
2. Remove existing opportunities, duplicates, opted-out contacts, and contacts already in an active sequence.
3. Match each prospect's role and account context to an approved message theme.
4. Generate a concise sequence using approved claims only.
5. Require human review before the first send of a new sequence.
6. Send using a controlled cadence and enforce send caps.
7. Stop the sequence on **any reply**, not only a positive reply.
8. Send every reply into the same intent and BANT qualification flow used for inbound leads.

## 8. Common reply-understanding and qualification flow

### 8.1 Intent classification

Every reply should first be classified into an operational intent:

| Intent | Example | Required action |
|---|---|---|
| **Interested** | "Yes, we are reviewing this next quarter." | Extract qualification evidence and advance |
| **Question** | "Does this support Islamic lending?" | Answer only from approved knowledge, then continue qualification |
| **Not now** | "Contact me after our budget cycle." | Record reason and permitted follow-up date |
| **Referral** | "Our Transformation Director owns this." | Capture referral and route according to policy |
| **Wrong person** | "I do not handle lending systems." | Stop this sequence and record disposition |
| **Out of office** | Automated absence response | Pause and resume within policy |
| **Not interested** | "We are not considering a change." | Close or suppress as configured |
| **Unsubscribe** | "Remove me from your list." | Suppress immediately; send no further sales outreach |
| **Ambiguous** | Meaning cannot be determined reliably | Escalate to a human with the thread attached |

### 8.2 BANT qualification

BANT is a structured evidence model, not four questions that must be asked mechanically.

| Signal | What it means | Evidence examples |
|---|---|---|
| **Budget** | A funded initiative, budget owner, or credible spending context exists | "Funding is approved for FY27" |
| **Authority** | The contact is a decision-maker, influencer, or can identify the buying group | "I will involve our CIO" |
| **Need** | A specific business problem connects to the product | "We need to replace our legacy lending platform" |
| **Timeline** | A dated evaluation, RFP, procurement, or go-live window exists | "Vendor selection starts in Q1" |

For every signal, the agent records:

- **Status:** confirmed, inferred, missing, or contradicted
- **Evidence:** the exact relevant reply excerpt
- **Source:** message identifier and timestamp
- **Confidence:** model confidence in the extraction

The agent must never turn an inference into a confirmed fact.

### 8.3 Qualification decision

The threshold is configurable, but the prototype must make it explicit.

One simple demonstration policy is:

- **Qualified:** Need is confirmed, Timeline is confirmed or credible, and Authority or Budget has evidence.
- **Partial:** interest or Need is present, but two or more material signals are missing.
- **Nurture:** ICP fit exists, but the stated timeline is outside the active sales window.
- **Human review:** confidence is low, evidence conflicts, or the prospect asks a commercial or legal question.
- **Suppressed:** unsubscribe, explicit no-contact request, or policy prohibition.

The agent may ask **one focused follow-up question** to fill the most important missing signal. It should not interrogate the prospect with a BANT questionnaire.

## 9. What makes this genuinely agentic

An email generator is not an agent. The AI SDR becomes agentic because it works toward a goal across multiple steps, observes the result of each action, maintains state, makes bounded decisions, uses tools, and chooses the next permitted action.

### Agentic loop

```text
OBSERVE
Read lead state, source, account context, consent, CRM history and latest reply.

REASON
Identify the current stage, missing evidence, confidence, risks and best permitted next action.

ACT
Use a tool: enrich, query CRM, draft, request approval, send, suppress, create task or alert AE.

VERIFY
Confirm the tool succeeded, the CRM state changed correctly and guardrails were respected.

WAIT
Pause for an external event such as a reply, approval or human decision.

RESUME
Continue from stored state without repeating completed actions.
```

### Agent goal

> Move an eligible prospect to the correct next sales state using the fewest necessary, policy-compliant actions, while preserving evidence and human control.

### Agent state

The agent should persist at least:

```yaml
lead_id: unique lead identifier
account_id: matched CRM account
source: website | webinar | event | ad | outbound
product_or_theme: relevant offering or campaign theme
icp:
  status: pass | fail | unknown
  reasons: []
consent:
  channel: email
  status: allowed | blocked | unknown
sequence:
  id: sequence identifier
  step: current cadence step
  status: draft | awaiting_approval | active | paused | stopped
latest_intent: interested | question | not_now | referral | wrong_person | unsubscribe | ambiguous
bant:
  budget: {status: missing, evidence: null, confidence: 0.0}
  authority: {status: missing, evidence: null, confidence: 0.0}
  need: {status: missing, evidence: null, confidence: 0.0}
  timeline: {status: missing, evidence: null, confidence: 0.0}
qualification: qualified | partial | nurture | suppressed | human_review
next_action: explicit permitted action
owner: human SDR or AE identifier
audit_log: []
```

### Tools the agent needs

| Tool | Purpose | Important control |
|---|---|---|
| **Lead intake** | Receive inbound leads and source metadata | Validate required fields |
| **Enrichment** | Add company and role information | Use approved/mock sources and retain provenance |
| **CRM lookup/update** | Detect duplicates and update lead/opportunity state | Idempotent writes and ownership checks |
| **ICP evaluator** | Apply transparent target-customer rules | Return pass/fail reasons |
| **Knowledge retrieval** | Ground product claims and approved messaging | Refuse when no approved answer exists |
| **Message drafting** | Produce contextual email copy | No invented facts or unsupported personalisation |
| **Approval** | Obtain human review for new sequences or risky content | No send before approval where required |
| **Email send/simulator** | Send or simulate controlled outreach | Test addresses only in the hackathon |
| **Reply reader** | Fetch and thread incoming replies | Preserve full message context |
| **Intent/BANT extractor** | Produce structured evidence from replies | Evidence spans and confidence required |
| **Scheduler** | Advance cadence or follow-up dates | Stop on reply and enforce caps |
| **Alert/task creator** | Hand off to SDR or AE | Attach summary, evidence and thread |
| **Suppression service** | Enforce opt-out and no-contact rules | Must override all campaign logic |

### Decision policy

The language model proposes actions, but deterministic policy checks authorize them.

```text
IF contact is suppressed -> no outreach action is permitted.
IF an active opportunity exists -> route to owner; do not start a new sequence.
IF first send belongs to a new sequence -> require human approval.
IF any reply arrives -> stop the active sequence.
IF intent is unsubscribe -> suppress immediately.
IF confidence is below threshold -> create human-review task.
IF commercial/legal commitment is requested -> escalate; do not answer autonomously.
IF qualification threshold is met -> update opportunity and alert AE.
```

This separation is essential: **AI interprets language; policy controls consequential actions.**

## 10. How to frame the solution

### Problem statement

> Inbound and outbound prospects are under-engaged because human SDRs cannot respond instantly, personalise every interaction, interpret every reply, and maintain consistent qualification and CRM hygiene at scale.

### Solution statement

> Our agentic AI SDR turns inbound enquiries and approved outbound cohorts into evidence-backed sales opportunities. It enriches and ICP-checks prospects, runs contextual outreach, understands replies, extracts BANT signals, chooses the next permitted action, and hands qualified opportunities to the correct salesperson with a complete audit trail.

### Value proposition

- Faster first response
- More consistent prospect engagement
- Better use of human SDR and AE time
- Evidence-based qualification instead of subjective scoring
- Fewer missed replies and duplicate contacts
- Safer outreach through approval, suppression, and escalation controls

### Differentiator

> The differentiator is not AI-written email. It is the closed-loop system that observes, decides, acts through tools, waits for real-world responses, resumes from state, and routes each prospect correctly.

### Elevator pitch

> The AI SDR is a controlled digital sales-development teammate. It engages approved prospects, understands what they say, gathers qualification evidence naturally, and delivers sales-ready opportunities to humans - without inventing claims or sending uncontrolled outreach.

## 11. Messaging principles

Every customer-facing message should be:

- **Relevant:** tied to the source, account, role, or stated interest.
- **Concise:** one purpose and one clear next action.
- **Grounded:** based only on approved product and campaign knowledge.
- **Natural:** conversational rather than a visible BANT questionnaire.
- **Respectful:** no pressure, fake urgency, or repeated contact after rejection.
- **Traceable:** linked to its template, retrieved facts, and approval status.

### Good inbound example

> Hi Aisha, thank you for your enquiry about modernising lending operations. To connect you with the right specialist, could you share whether you are evaluating a replacement platform or improving an existing system, and when you expect the initiative to begin?

### Good outbound example

> Hi Omar, many GCC compliance teams are evaluating how AI can reduce manual AML investigation without weakening review controls. We have prepared a short overview for banking leaders. Is this an active priority for your team this year?

### Poor example

> We are the best platform in the market and can guarantee major savings. Can you share your budget, authority, need and timeline?

The poor example invents superiority, implies an unsupported outcome, and exposes the qualification framework instead of having a useful conversation.

## 12. Handoff package

When the agent routes a qualified opportunity, the AE should receive:

- Lead and account identity
- Lead source and campaign context
- Product or theme
- ICP score and reasons
- Intent classification
- BANT status with evidence excerpts
- Missing or conflicting information
- Complete conversation thread
- Existing CRM opportunity or owner information
- Recommended next action
- Confidence and any escalation flags

Example:

```text
Opportunity: Gulf Horizon Bank - Lending Modernisation
Contact: Director of Digital Transformation
Source: Website enquiry
ICP: Pass - GCC bank, target role, target institution size
Need: Confirmed - replacing legacy lending platform
Timeline: Confirmed - vendor evaluation in Q1
Authority: Confirmed - contact leads evaluation; CIO joins next meeting
Budget: Inferred - funded transformation programme mentioned
Recommended action: AE discovery call within one business day
Risk: Do not quote pricing until discovery and internal approval
```

## 13. Guardrails and human control

1. **Approval mode:** a human reviews the first send of every new sequence.
2. **Contact hygiene:** one active sequence per contact, duplicate detection, send caps, and regional consent checks.
3. **Immediate stop:** any reply stops the automated sequence until the reply is classified.
4. **Opt-out enforcement:** unsubscribe and no-contact requests override every campaign rule.
5. **No invention:** only approved product claims and known customer/account facts may be used.
6. **No commitments:** pricing, discounts, contracts, SLAs, legal positions, and guarantees go to humans.
7. **Confidence-based escalation:** ambiguous intent or weak evidence routes to a human.
8. **Full auditability:** store inputs, retrieved facts, model output, policy decision, tool result, and human approval.
9. **Synthetic hackathon data:** use only mock, synthetic, public, or properly controlled test data and inboxes.

## 14. MVP for the hackathon

### Must demonstrate

- Two inbound sources with recorded source metadata
- Mock or Apollo-style enrichment
- Transparent product-specific ICP decision
- Website enquiry response with qualifying questions
- Reply ingestion and intent classification
- Structured BANT extraction with evidence
- Routing to qualified, partial, nurture, suppressed, or human review
- One outbound cohort and personalised multi-step sequence
- Automatic stop on reply
- Shared inbound/outbound qualification flow
- AE alert with complete opportunity summary
- Human approval and opt-out controls

### Do not overbuild

- A production CRM integration is unnecessary if a realistic mock demonstrates the contract.
- One excellent email channel is better than several incomplete channels.
- A transparent rules-plus-LLM workflow is better than an unexplained predictive score.
- A working state transition is more valuable than a complex dashboard.

## 15. Recommended demo story

### Demo 1: inbound-to-qualified

1. A website enquiry arrives for a lending-platform modernisation topic.
2. The agent records the source and enriches the person and bank.
3. The UI shows why the prospect passes the ICP rules.
4. The agent retrieves approved messaging and drafts two focused questions.
5. A human approves the first send.
6. A scripted reply arrives with Need, Timeline, and Authority evidence.
7. The agent stops the sequence, classifies the reply, and highlights the evidence.
8. The qualification policy marks the lead as qualified.
9. The agent creates or updates the CRM opportunity and alerts the AE.
10. The AE sees the full thread, BANT evidence, and recommended next action.

### Demo 2: outbound-to-human-review

1. The operator defines Heads of Compliance at GCC banks as the cohort.
2. The agent removes duplicates, suppressions, and existing opportunities.
3. It creates role-aware messaging for an approved AML theme.
4. The first sequence is approved and simulated.
5. A prospect replies with an ambiguous question.
6. The sequence stops immediately.
7. The agent identifies low confidence and creates a human SDR task instead of guessing.

These two stories demonstrate autonomy, state, tool use, policy control, and human handoff.

## 16. Success measures

### Business metrics

- Median first-response time
- Reply rate
- Positive-reply rate
- Qualified-opportunity rate
- Time from reply to AE alert
- Meetings or discovery calls created
- Human SDR time saved

### Quality metrics

- Intent-classification accuracy
- BANT extraction precision and recall
- Evidence-grounding rate
- ICP decision consistency
- Duplicate-contact prevention rate
- Correct routing rate
- Human override rate

### Safety metrics

- Unsubscribe compliance rate
- Messages sent after reply or suppression - target: zero
- Unsupported product claims - target: zero
- Commercial commitments made autonomously - target: zero
- Low-confidence cases escalated correctly

## 17. Evaluation alignment

| Judging criterion | How the prototype should prove it |
|---|---|
| **Business value and GTM fit** | Show faster response and a useful AE handoff |
| **Quality and accuracy** | Display intent, BANT evidence, confidence, and no invented facts |
| **End-to-end completeness** | Demonstrate intake through real state transition and handoff |
| **Guardrails and human control** | Show approval, suppression, stop-on-reply, and escalation |
| **Architecture and extensibility** | Separate agent reasoning, deterministic policy, tools, and state |
| **Presentation** | Use two short stories and show observable actions rather than architecture claims |

## 18. Final mental model

```text
The AI SDR is not:
    Lead list + AI email writer

The AI SDR is:
    Goal
    + persistent lead state
    + approved knowledge
    + controlled tools
    + observable customer replies
    + evidence-based decisions
    + deterministic guardrails
    + human ownership of consequential outcomes
```

> [!success] Final framing
> **Engage quickly. Understand the reply. Qualify with evidence. Take the next permitted action. Hand the right opportunity to the right human.**
