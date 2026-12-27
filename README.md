# Sortkiln · v2

A three-party paper intake contract that separates shipment claims from inspection, holds conflicting lots and requires substantive reinspection before release.

Studionet 61999 · `0x690cC71FD32f044e1b37894B8BC2022C5068Fdc3`

[Contract](contracts/main.py) · [Transaction hashes, arguments and state snapshots](evidence.json)



## Integration

1. Supplier calls `dispatch(lot, receiver, lab, grams, reject, manifest)`. The lot is 1–24 ASCII alphanumerics. Sender, receiver and lab must differ. Mass is declared in whole grams, from 1 to 50000, with reject mass bounded by total. The record key is the lowercase supplier address plus / and the case-sensitive lot.
2. Receiver calls `examine(key, 0, text)`. Describe current contents and how they were inspected. A battery or another hazardous item puts the lot in quarantine. Contradiction, indirect reports, uncertain evidence or soiling can require inspection. A clean, directly observed matching load can settle immediately.
3. The lab alone can call `examine(key, 1, text)` and, if still open, revision 2. Clearing a hold requires a direct full reinspection describing physical removal or resolution and a clean result. A previously held lot cannot be released by hearsay. After three total reports the route is locked even if unresolved. Sealed quarantine never means approved.

The business decision combines material, firsthand basis, discrepancy and remediation. The final mass test sends more than 3% declared reject mass to resort. Exactly 3% remains paper. Reports never rewrite the original mass. A consumer must check both the sealed flag and the route.

The battery exclusion is a fixed policy derived from [US EPA battery recycling guidance](https://www.epa.gov/recycle/frequent-questions-lithium-ion-batteries). There is no live regulatory feed. The 3% boundary is an example mill policy. Without validator interpretation the receiver or a trusted service would control both the meaning of conflicting reports and whether the lab's work resolves them. The protocol cannot verify weights, signatures on external reports or physical safety. Never use this demonstration for actual disposal decisions.

## Replay and trust assumptions

Read `inspect_record(key)` and JSON-decode the returned string. Missing keys yield an empty object. See each step's readKey in the evidence file. To replay on a fresh instance deploy the Python source unchanged with no constructor arguments and substitute your own test wallets throughout. The previous deployment remains separate. V1 records were not migrated.

Free text is limited to 6–480 characters. Each validator reads the evidence independently. A local check demands a verbatim quote and permitted field values. Different quotes and JSON key orders are allowed. Only the ordered tuple of findings enters strict equivalence. Settlement runs deterministically after consensus. Quotes check grounding, not truth. Model errors, injection, explicit disagreement and unavailable validators can prevent a decision. Check the current state before trying again. Distinct addresses do not establish separate people or institutions.

Run `python -B -m unittest -v` for offline tests with scripted assessments. The tests isolate state transitions from the live network. The evidence file records actual Studionet calls separately.
