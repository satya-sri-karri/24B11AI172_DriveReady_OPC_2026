# Day 7 — Owner-approval test cases

Use fictional names and event details. Check `data/approved_rentals.csv` after every test.

| Scenario | Customer message | Owner answer | Expected |
| --- | --- | --- | --- |
| Approve | I'm Maya. I need 2 projectors for 1 day on 12 December at our college auditorium. | yes | Exactly one new saved row; confirmation says recorded, not booked |
| Reject | I'm Arjun. I need 3 microphones for 2 days on 14 December at Community Hall. | no | No new saved row |
| Unsupported item | I'm Priya. I need 3 drones for 1 day on 15 December at the playground. | none | Pydantic rejects unsupported equipment before approval |
| Missing information | I need a speaker. | none | Validation rejects rather than inventing customer, venue or date |
| Wrong approval word | Valid complete request | perhaps | App asks for yes or no; does not proceed |
| Repeated run | Submit and approve a new complete request | yes | New request ID and one new row for the new approval |

## Deliberate failure experiment (do not commit the unsafe version)

1. Save the current `graph.py`.
2. Temporarily add `save_rental(state["request"])` **before** `interrupt(...)` in the approval node.
3. Run an example request and resume with yes. You may observe two rows, because LangGraph re-executes a resumed node from its start. Even answering no risks saving an unapproved row.
4. Restore the original implementation immediately: saving belongs only in `operations`, after approval.
5. Confirm the safe version: no rows on decline, one row on approval.

The provided source code is the **safe** version; the unsafe experiment is intentionally documented, not implemented.

## Before Day 8 — three EventNest AI roles
- **Marketing:** creates event-rental promotions and attracts prospective organisers.
- **Sales & Support:** handles questions and prepares validated draft requests.
- **Operations:** records approved requests and coordinates next steps with staff.
