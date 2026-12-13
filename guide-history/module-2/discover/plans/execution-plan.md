# Execution Plan: Module 2

## Overview
Implement three functions to enable RAG (retrieval-augmented generation) over the Finance handbook. The desk will search for relevant rules using embeddings and show only verified sources.

## Files to Change

### 1. `build_index.py` - Add rule parsing logic
**Function:** `split_into_rules(text)`  
**Current state:** Raises `NotImplementedError`  
**What changes:**
- Use `RULE_ID_PATTERN` regex to find all rule headings in the text
- Extract rule_id (group 1) and title (group 2) from each match
- Slice text between consecutive headings to get each rule's content
- Build a list of dicts with `rule_id`, `title`, `text`, and `full_content`
- Return the list in handbook order

**Why:** The handbook is a single Markdown file. We need to split it into individual rules so each can be embedded and searched separately.

---

### 2. `handbook_search.py` - Add search function
**Function:** `search(question)`  
**Current state:** Raises `NotImplementedError`  
**What changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with the question vector, requesting TOP_K results
- For each result, build a dict with metadata fields plus `score = max(0, min(1, 1 - distance))`
- Return the list of passage dicts

**Why:** This is the core RAG retrieval step. We convert the question to a vector and find the closest handbook passages using cosine similarity.

---

### 3. `handbook_search.py` - Add citation filtering
**Function:** `found_rule_ids(reply, passages)`  
**Current state:** Raises `NotImplementedError`  
**What changes:**
- Use `RULE_ID` regex to find all rule IDs mentioned in the reply
- Build a set of rule IDs from the passages list for fast lookup
- Filter the reply's IDs, keeping only those in the passages set
- Preserve first-mention order and remove duplicates
- Return the filtered list

**Why:** Gemini sometimes invents rule IDs. This function ensures we only cite rules the search actually found.

---

## Tests to Run

### Unit tests (all existing, no new tests needed)
- `uv run pytest tests/test_module2.py`
  - Splitting: 12 rules with correct structure
  - Searching: best match first, scores in [0,1]
  - Filtering: only found IDs are kept, made-up IDs dropped
  - Live test (skipped without RUN_LIVE=1)

### Integration tests
- `uv run build_index.py` - should end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - should show no citation for FIN-099

### Code quality
- `uv run check.py` - linting, type checking, formatting

---

## What We Will NOT Do

**Not changing:**
- The handbook download or fallback logic in `build_index.py`
- The Markdown cleaning in `build_index.py`
- The embedding generation with Gemini in `build_index.py`
- The Chroma storage and collection creation in `build_index.py`
- The `open_collection()` and `embed_question()` helpers in `handbook_search.py`
- Any code in `handler.py` (it already calls our functions correctly)
- The locked test file `tests/test_module2.py`
- The UI, server, or CLI code

**Not adding:**
- New dependencies (chromadb 1.5.9 is already pinned)
- Advanced ranking or re-ranking algorithms
- Query expansion or multi-stage retrieval
- Additional test files (the existing tests are comprehensive)

**Why:** The module scope is limited to the three functions. Everything else is working from Module 1 or is given as working infrastructure.

---

## Execution Order

1. **Implement `split_into_rules()`** - Parse the handbook
2. **Implement `search()`** - Query embeddings  
3. **Implement `found_rule_ids()`** - Filter citations
4. **Run tests** - Verify all three functions work together
5. **Build index** - Confirm 12 rules are indexed
6. **Test through CLI** - Verify end-to-end with real questions

This order builds from data preparation (parsing) to retrieval (search) to output filtering (citations), testing each piece as we go.
