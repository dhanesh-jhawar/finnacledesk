# Requirements Verification Questions - Module 2

## Question 1: Handling rule text boundaries
When splitting the handbook into rules, the text of each rule should run from the end of its heading to the start of the next heading. The handbook has a main heading "## **Expense rules**" followed by rule headings like "### **FIN-001 Meals**". Should the text of FIN-001 include any text between the main heading and the first rule heading, or should we only capture text after each rule heading?

A. Include any text between "## **Expense rules**" and the first rule heading in FIN-001's text  
B. Skip any text between section headings and rule headings; each rule's text starts immediately after its own heading (recommended)  
C. Put such text into a separate introductory passage  
D. Other (please describe)

**Recommended:** B - The pattern in the handbook shows rules are self-contained paragraphs after each ### heading. Text before the first rule heading is not part of any rule.

[Answer]:B

---

## Question 2: Score range when distance exceeds 1
Cosine distance can theoretically be negative (vectors pointing opposite directions) or exceed 1 in some edge cases. When we calculate score = 1 - distance and clamp it to [0, 1], should we:

A. Clamp negative scores to 0 and scores above 1 to 1 (recommended)  
B. Take the absolute value before clamping  
C. Raise an error if distance is outside [0, 1]  
D. Other (please describe)

**Recommended:** A - The task says "kept between 0 and 1". Simple clamping handles any edge case without failing.

[Answer]:A

---

## Question 3: Handling empty or malformed rule text
If a rule heading is found but has no text (or only whitespace) before the next heading, should we:

A. Include it in the results with empty text (recommended)  
B. Skip it entirely and don't add it to the rules list  
C. Raise an error  
D. Other (please describe)

**Recommended:** A - The handbook is well-formed, but robust code includes the rule with empty text. The test expects exactly 12 rules.

[Answer]:A

---

## Question 4: Rule ID matching in found_rule_ids()
When scanning the reply for rule IDs, the pattern `\b[A-Z]+-\d{3}\b` could match IDs from different handbooks (e.g., AUTO-001, HR-017) that aren't in the Finance handbook. Should we:

A. Return any ID that matches the pattern and is in the passages list, even if it's not a Finance (FIN-xxx) rule (recommended)  
B. Only return IDs that start with "FIN-"  
C. Return all matching IDs from the reply, even if they're not in passages  
D. Other (please describe)

**Recommended:** A - The task says "the rule IDs the reply names that the search found". If the search found AUTO-001 and the reply mentions it, include it. The test shows FIN-001 and FIN-011 as found passages.

[Answer]:A

---

## Question 5: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001 says this. Also FIN-001 covers..."), should found_rule_ids() return:

A. Each ID only once, in the order it first appears (recommended)  
B. The ID multiple times, once per mention  
C. A count of how many times each ID was mentioned  
D. Other (please describe)

**Recommended:** A - The task says "in the order the reply first names them", implying one appearance per ID. The desk will show each citation once.

[Answer]:A

---

## Assumptions

1. **The handbook format is stable**: Each rule starts with `### **RULE-ID Title**` and the RULE_ID_PATTERN correctly matches all rule headings.

2. **Chroma returns valid results**: The collection query returns lists (ids, distances, metadatas, documents) with matching lengths, and distances are numeric values we can process.

3. **The embeddings are already normalized**: Cosine distance from Chroma with `hnsw:space: cosine` returns values we can directly use in the formula score = 1 - distance.

4. **TOP_K is sufficient**: Returning TOP_K=5 passages gives enough context for Gemini to answer most questions without overwhelming the prompt.

5. **Case sensitivity matters**: Rule IDs are uppercase (FIN-001, not fin-001), and we match them case-sensitively in found_rule_ids().
