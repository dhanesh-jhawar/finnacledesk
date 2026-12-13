# Test Report: Module 2 - RAG over the handbook

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ All tests passed

```
============================ 6 passed, 1 skipped in 3.09s ============================
```

**Tests passed:**
- `test_the_handbook_splits_into_its_12_rules` - Handbook correctly split into 12 rules
- `test_each_rule_has_its_id_title_and_text` - Each rule has correct structure (FIN-001 contains "2,500", not "FIN-003")
- `test_the_closest_rule_comes_first` - Best match (FIN-003) is first with score > 0.99
- `test_passages_are_best_first_with_all_their_fields` - Results sorted by score, all fields present, scores in [0,1]
- `test_only_rule_ids_the_search_found_are_kept` - FIN-099 filtered out, only FIN-001 kept
- `test_a_made_up_rule_is_never_shown_as_a_source` - Handler correctly filters citations to show only FIN-001

**Test skipped:**
- `test_live_the_meal_question_finds_fin_001` - Live test (requires RUN_LIVE=1)

---

## Index Building

**Command:** `uv run build_index.py`

**Result:** ✅ Index built successfully

```
  - Rules indexed: 12
```

The index contains all 12 rules from the handbook, embedded with Gemini and stored in ChromaDB.

---

## End-to-End Integration Tests

### Test 1: Real question with valid rule

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ FIN-001 cited correctly

```json
{
  "reply": "Based on rule FIN-001, your meal limit (the whole bill) depends on your grade, which is set out in HR-017:\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Verification:**
- Reply mentions FIN-001 ✓
- Citations list contains only FIN-001 ✓
- Confidence level is "verified" ✓

---

### Test 2: Question about non-existent rule

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ FIN-099 correctly filtered out

```json
{
  "reply": "The provided handbook passages do not contain a rule with the ID FIN-099. If you have questions about rules not covered in the handbook, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Verification:**
- No "citations" field present (no valid citations) ✓
- FIN-099 not shown as a source ✓
- Confidence level is "unsure" ✓

---

## Code Quality Checks

**Command:** `uv run check.py`

**Result:** ✅ All checks passed

```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks passed:**
- Environment variables configured
- Web routes working (/, /api/employees, /api/chat)
- Gemini API responding
- LangSmith tracing configured
- Handler returning valid responses
- Handbook index exists

---

## Summary

All three functions implemented successfully:

1. **`split_into_rules()`** - Parses the handbook into 12 rules using regex, extracting rule_id, title, text, and full_content
2. **`search()`** - Queries the vector database, returns TOP_K passages with similarity scores from 0 to 1
3. **`found_rule_ids()`** - Filters reply citations to show only rule IDs the search actually found

The RAG pipeline is working end-to-end: questions are embedded, relevant passages are retrieved from the handbook, Gemini generates answers based on those passages, and only verified sources are shown to users.
