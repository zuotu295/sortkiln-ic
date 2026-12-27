# Sortkiln

A paper intake primitive that turns free-text material descriptions into mass-weighted routes and irreversible inspection or quarantine holds.

Intelligent Contracts · [Contract](contracts/main.py) · [Receipts and sample state](evidence.json)

An operator supplying both the evidence and a clean-paper flag could hide contamination. Validators interpret the submitted words using the mill policy. A deterministic mass ledger then calculates disposition. Without GenLayer a trusted intake classifier would control the flags.

## Integrate

Use `intake(lot, revision, description, grams)` with a 1–24 character ASCII alphanumeric lot, current item count and 1–50000 grams. The key is lowercase sender address followed by a slash and the case-sensitive lot. Each lot accepts at most 16 entries.

* FIBRE adds clean mass. REJECT adds contaminated mass. The route is resort only when reject × 100 exceeds total × 3. Adding clean material can change an unsealed route.
* HAZARD immediately seals to quarantine. HOLD immediately seals to inspection. Neither can be diluted away. Use `seal(lot, revision)` to freeze an ordinary lot. Consumers should only act on sealed results.
* Try 970 g clean dry uncoated cardboard, then 30 g oily paper. The route remains paper at exactly 3%. A discarded battery then locks the batch.

This synthetic policy cannot inspect physical materials or verify weights. It is a workflow example and must not be used to clear actual hazardous waste.

## Verify on Studionet

Contract `0xFf06e4d00B594b041D12562D8942ec5B965f53Fc` on chain 61999. Call `inspect_record("0x889867a9889c5574af2c769a1fa089af5b4fa816/Q1")` and JSON-decode the returned string. Missing records return an empty object. The evidence file captures synthetic examples at decision time. Accepted transactions can still be appealed. Later writes may change live state.

Deploy the unchanged Python file in GenLayer Studio with no constructor arguments to get an isolated instance. Use 6–480 characters per free-text field. Each validator independently runs the same constrained prompt inside [strict equivalence](https://docs.genlayer.com/developers/intelligent-contracts/equivalence-principle). Only the business label enters comparison. Invalid labels raise an error. Model disagreement can delay or prevent settlement. Prompt injection and correlated model mistakes remain possible.

Run `python -B -m unittest -v` with Python 3.10+ for deterministic transition and rejection tests. These script the oracle and do not simulate network consensus. Compare the sample state with the public receipts for the live path.
