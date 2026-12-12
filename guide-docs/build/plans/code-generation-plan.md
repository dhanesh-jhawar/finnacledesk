# Code Generation Plan: Module 2

## Steps

### Step 1: Implement split_into_rules() in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the text
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text slice from end of current heading to start of next heading (or end of file)
- [x] Strip whitespace from the text slice
- [x] Create full_content as f"{rule_id} {title}\n\n{text}"
- [x] Return list of dicts with rule_id, title, text, full_content

**Why:** The regex finds headings like "### **FIN-001 Meals**". We need to parse each one and capture the text that follows it up to the next heading. The full_content format matches what Gemini will see when searching.

---

### Step 2: Implement search() in handbook_search.py
- [x] Call embed_question(question) to get the query vector
- [x] Call open_collection() to get the Chroma collection
- [x] Call collection.query() with query_embeddings=[vector], n_results=TOP_K, include=["metadatas", "distances"]
- [x] Extract the first result lists: distances[0], metadatas[0]
- [x] Build passages list: for each result, create dict with metadata fields and score = max(0, min(1, 1 - distance))
- [x] Return the passages list

**Why:** Chroma's query() returns nested lists (one per query). We pass one query, so we use index [0]. The score formula converts cosine distance to similarity and clamps it to [0,1].

---

### Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Use RULE_ID.findall() to extract all rule IDs from the reply
- [x] Create a set of rule IDs from passages: {p["rule_id"] for p in passages}
- [x] Filter reply IDs: keep only those in the passages set, preserving order
- [x] Remove duplicates while preserving first occurrence
- [x] Return the filtered list

**Why:** We use a set for O(1) lookup to check if each mentioned ID was actually found. We preserve order because the desk shows citations in the order the reply mentions them. Removing duplicates ensures each rule appears only once.

---

### Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass except the live test (which is skipped)
- [x] If any test fails, debug and fix before proceeding

**Why:** Unit tests verify each function in isolation with fake data. All must pass before we try building the real index.

---

### Step 5: Build the index with real data
- [x] Execute `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

**Why:** This confirms split_into_rules() works with the real handbook and the embeddings are stored correctly.

---

### Step 6: Test end-to-end with CLI
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001
- [x] Verify citations list contains only rules mentioned in the reply
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears (since it doesn't exist)

**Why:** These integration tests confirm the full RAG pipeline works: question → embedding → search → Gemini → filtered citations.

---

### Step 7: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass (linting, type checking, formatting)
- [x] Fix any issues found

**Why:** Ensures code meets project standards before finishing.

---

## Implementation Notes

**For split_into_rules():**
- The pattern has two groups: `([A-Z]+-\d{3})` for the ID and `(.+?)` for the title
- Use `.start()` and `.end()` from regex matches to slice the text between headings
- The last rule's text goes from its heading to the end of the file

**For search():**
- Chroma's query() signature: `query(query_embeddings, n_results, include)`
- The result structure is `{"distances": [[...]], "metadatas": [[...]], ...}`
- Each inner list corresponds to one query; we only send one query

**For found_rule_ids():**
- `RULE_ID.findall(reply)` returns all matches as strings
- Use dict.fromkeys() to deduplicate while preserving order: `list(dict.fromkeys(filtered_ids))`
- An empty passages list should return an empty result list
