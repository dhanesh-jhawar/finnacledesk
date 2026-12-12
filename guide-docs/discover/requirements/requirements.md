# Requirements: Module 2 - RAG over the handbook

## Goal

Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers Finance questions from the company handbook instead of from Gemini's general knowledge. The desk must show sources so the Finance team can verify every answer.

## Functional Requirements

### FR1: Parse the handbook into searchable rules
**Requirement:** Split the handbook into one passage per rule, extracting the rule ID, title, and text from each heading and paragraph.

**Details:**
- Each rule starts with a heading matching the pattern `### **FIN-001 Title**` (or AUTO-001, HR-017, etc.)
- A rule's text runs from the end of its heading to the start of the next heading or end of file
- Each rule produces a dict with: `rule_id`, `title`, `text`, and `full_content` (the formatted text that gets embedded)
- The handbook has exactly 12 rules

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` pass, confirming 12 rules with correct IDs, titles, and text boundaries.

---

### FR2: Find the most relevant handbook passages for a question
**Requirement:** Given a question, return the TOP_K (5) most relevant handbook passages, ranked by semantic similarity using embeddings.

**Details:**
- Convert the question to a vector using Gemini embeddings (task type RETRIEVAL_QUERY)
- Query the Chroma vector database (which stores passage embeddings with task type RETRIEVAL_DOCUMENT)
- Calculate a similarity score for each result: score = max(0, min(1, 1 - cosine_distance))
- Return passages sorted best-first, each including rule_id, title, text, source, and score

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` pass, showing the fake embedder returns FIN-003 first with score > 0.99, and all results are properly ordered with scores in [0,1].

---

### FR3: Show only verified sources
**Requirement:** From the passages the search found, return only the rule IDs that the AI reply actually mentions, in the order they first appear in the reply.

**Details:**
- Scan the reply for rule IDs matching the pattern `\b[A-Z]+-\d{3}\b` (e.g., FIN-001, AUTO-001, HR-017)
- Keep only IDs that appear in the search results (passages list)
- Return each ID once, in first-mention order
- A rule ID Gemini invents (like FIN-099) never appears in the results if the search didn't find it

**Test:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` pass, confirming FIN-099 is filtered out and only FIN-001 appears as a citation.

---

## Guardrails

### G1: No hallucinated sources
**What must never happen:** The desk shows a rule ID as a source when that rule was not in the search results.

**How code enforces it:** `found_rule_ids()` filters the reply's rule IDs against the passages list. Only IDs present in `passages` are returned. The handler uses this filtered list to build the citations, so a made-up ID like FIN-099 never reaches the UI.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` confirms that when Gemini mentions FIN-099 but only FIN-001 and FIN-011 were found, only FIN-001 appears in citations.

---

### G2: Rules don't overlap
**What must never happen:** One rule's text includes the next rule's heading or text, making passages incorrect or duplicated.

**How code enforces it:** `split_into_rules()` captures text from the end of a rule's heading to the start of the next heading (or end of file), with leading/trailing whitespace trimmed. The regex finds all headings first, then slices text between them.

**Test:** `test_each_rule_has_its_id_title_and_text()` confirms FIN-001's text contains "2,500" (its own content) but not "FIN-003" (the next rule's ID).

---

### G3: Score is bounded
**What must never happen:** A similarity score outside [0, 1] confuses the confidence logic or breaks the UI.

**How code enforces it:** After computing `1 - distance`, the score is clamped: `max(0, min(1, score))`. This handles any edge case where Chroma returns unexpected distance values.

**Test:** `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

---

## Implementation Scope

**In scope:**
1. `split_into_rules(text)` in `build_index.py` - parse handbook into 12 rule dicts
2. `search(question)` in `handbook_search.py` - return TOP_K passages with scores
3. `found_rule_ids(reply, passages)` in `handbook_search.py` - filter cited IDs

**Out of scope:**
- Changing the download, cleaning, embedding, or Chroma storage logic
- Modifying `handler.py`, `main.py`, or the UI
- Changing the locked test file `tests/test_module2.py`
- Improving embeddings, ranking, or chunking strategies (future work)

---

## Success Verification

The module is complete when:

1. **Unit tests pass:** `uv run pytest tests/test_module2.py` shows all tests passed (live test skipped)
2. **Index builds correctly:** `uv run build_index.py` ends with "Rules indexed: 12"
3. **Real question works:** `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
4. **Hallucinated ID blocked:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. **Code quality passes:** `uv run check.py` shows all checks passing
