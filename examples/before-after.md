# Before and After Examples

All examples below use fictional engineering systems to illustrate the 6 structural techniques and the 5 anti-degradation guardrails. None of the system names, identifiers, or workflows come from private documents.

---

## Six Structural Techniques

### 1. Break Repetitive Openers and Front-Loaded Lead-Ins
*Context: Campus Equipment Lending API*

**Before (High Syntactic Symmetry)**
> Figure 2 shows the loan checkout endpoint for the Campus Equipment Lending API. The system checks whether the borrower badge is active before creating a loan record. To satisfy NFR-03, the API returns a structured JSON error when an item is overdue. A borrower can view active loans on the dashboard.

**After (Varied Subjects, Inverted Lead-in, Postponed Purpose)**
> Details of the loan checkout endpoint for the Campus Equipment Lending API are shown in Figure 2. Borrower badge status is verified prior to creating any new loan record. In addition, the API returns a structured JSON error for overdue items to satisfy NFR-03; active loans appear directly on the borrower dashboard.

**Why it works:** Consecutive `The` and `A` openers disappear, `Figure 2 shows` shifts to `are shown in Figure 2`, and the `To satisfy NFR-03` clause moves to the end of its sentence.

---

### 2. Unpack `that`-Clauses and `when`/`its` Lockstep
*Context: Bug Triage Dashboard*

**Before (Clause and Possessive Lockstep)**
> When an engineer opens the Bug Triage Dashboard, the client checks that the severity tag matches its assigned team policy. After a ticket is escalated, the service notes that its SLA timer has started and verifies that no duplicate alert exists.

**After (Nominalized Phrases and Temporal Prepositions)**
> Upon opening the Bug Triage Dashboard, the client validates the alignment of the severity tag with the assigned team policy. Escalation starts the SLA timer at the moment of transfer; an automated check confirms the absence of duplicate alerts.

**Why it works:** Three `that`-clauses and two `its` possessives collapse into concise noun phrases and a semicolon-linked second clause without losing technical precision.

---

### 3. Diversify Overused Modals, Verbs, and Prepositions
*Context: Warehouse Inventory Service*

**Before (High-Frequency Spec Defaults)**
> The Warehouse Inventory Service must check pallet weights through an external scale driver before dispatch. A stock record remains locked while the scanner displays the batch summary. The list shows three pending transfers that can be approved by a supervisor.

**After (Distributed Modals, Varied Verbs, Existential Framing)**
> The Warehouse Inventory Service needs to verify pallet weights via an external scale driver prior to dispatch. Each stock record stays locked while the scanner lists the batch summary. There are three pending transfers in the queue, and a supervisor is able to approve them individually.

**Why it works:** `must`, `check`, `through`, `remains`, `displays`, and `The list shows` shift to `needs to`, `verify`, `via`, `stays`, `lists`, and `There are`, breaking single-path lexical predictability.

---

### 4. Reshape Rhythm with Semicolons and Short Clauses
*Context: Course Enrollment Queue*

**Before (Overloaded Sentence with Participial Tail)**
> While the Course Enrollment Queue processes registration requests in FIFO order, it rejects concurrent submissions from the same student ID, ensuring that seat counts never drift under load, and then logs the final transaction state to the audit table.

**After (Balanced Semicolon Pair and Direct Sequence)**
> The Course Enrollment Queue processes registration requests in FIFO order; concurrent submissions from the same student ID are rejected immediately. Seat counts stay consistent under load, and then the service writes the final transaction state to the audit table.

**Why it works:** One 41-word clause chain splits into two crisp sentences with a semicolon and a direct `and then` step, eliminating both `While` and the `, ensuring...` participial tail.

---

### 5. Alternate Voice Across Adjacent Sentences
*Context: Notification Dispatcher*

**Before (Uniform Active Subject-Verb-Object Cadence)**
> The Notification Dispatcher reads pending messages from the outbox table. The worker formats each payload for email or SMS delivery. The system records every delivery attempt in the log. The retry scheduler re-queues failed messages after 60 seconds.

**After (Passive Locator, Active Step, Existential Rule, Direct Result)**
> Pending messages from the outbox table are read by the Notification Dispatcher (as shown in Figure 5). Workers format each payload for email or SMS delivery. There are separate log entries for every attempt; failed messages re-enter the retry queue after a 60-second delay.

**Why it works:** Four identical `The <noun> <verb>` sentences become four distinct grammatical structures within a single short paragraph.

---

### 6. Target Dense Prose While Preserving Structured Identifiers
*Context: Warehouse Inventory Service (`FR-07`)*

**Before (Prose and Labels Mixed)**
> `FR-07`: The administrator clicks `"Archive Batch"` to close a completed shipment. The system checks that all line items are reconciled before marking the batch archived. The system returns HTTP `409` if any exception remains open.

**After (Prose Diversified, Identifiers and UI Labels Untouched)**
> `FR-07`: Clicking `"Archive Batch"` closes a completed shipment. Prior to marking the batch as archived, the service verifies the reconciliation of every line item; any open exception causes the endpoint to return HTTP `409`.

**Why it works:** `FR-07`, `"Archive Batch"`, and HTTP `409` stay verbatim while the surrounding explanatory sentences vary in opening and clause linkage.

---

## Pitfalls to Avoid (Anti-Degradation Examples)

Mechanical paraphrasers often lower detector scores by damaging grammar or technical meaning. Reject rewrites that introduce any of the errors below.

| Guardrail | Damaged Rewrite (Do Not Ship) | Clean Fix |
| :--- | :--- | :--- |
| **1. Mandatory Articles** | `System writes entry to log. Row displays status.` | `The system writes an entry to the log. Each row displays its status.` |
| **2. Typo Hallucination** | `The validator ensues that the payload uses the DPTA format.` (from typos `ensue` / `data`) | `The validator ensures that the payload uses the data format.` |
| **3. Inverted Causality** | `Completed orders are blocked for deletion by audit records.` (unclear/inverted subject focus) | `Active audit records block deletion of completed orders.` |
| **4. Term & Register Drift** | `Guests can check the batch table; please see below for limits.` (dropped role name `operator` and injected casual web tone) | `Verified operators view the batch table; Table 4 lists the rate limits.` |
| **5. Broken Hyphens & Truncation** | `An open-ticket requires a wide-supervisor review depending on the queue depth and` | `An open ticket requires an organization-wide supervisor review depending on queue depth and priority.` |
