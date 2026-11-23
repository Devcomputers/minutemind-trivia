# Question bank authoring & editorial review

**Location:** `app/src/main/assets/questions.json` (UTF-8 JSON array). Contains exactly 8,000 items (1,000 per category) in this prototype.

Example:

```json
{
  "id": "world-<content-hash>",
  "category": "World",
  "question": "Which country has Nairobi as its capital?",
  "correct": "Kenya",
  "incorrect": ["Uganda", "Tanzania", "Rwanda"],
  "explanation": "Nairobi is the capital and largest city of Kenya.",
  "difficulty": "easy",
  "editorialStatus": "unreviewed",
  "provenance": "CountryInfo snapshot: capital"
}
```

### Categories

`World`, `Science`, `History`, `Technology`, `Nature`, `Sports`, `Film & TV`, `Everyday`.

### Required production QA

- Verify the correct answer and every wrong option independently using current reliable sources; country and film facts may be stale. Confirm that exactly one option is correct. Check for misleading prompts such as alternative film titles or countries with disputed capitals.
- **Review near-duplicates and overuse of templates.** Passing the unique-stem validator means the text differs, not that the underlying concept is unique. This 8,000-item technical bank contains many questions sharing templates or base facts and must be diversified for a premium product.
- Confirm the difficulty is appropriate for the target USA/UK audience, validate spelling and region-neutral terminology, and test with actual users.
- Avoid time-sensitive factual claims without an 'as of' date. Avoid copyrighted quotes, unlicensed images, inaccurate historical simplifications or content requiring paid data rights.
- Each question should include a specific useful explanation. Add source URL, reviewer, review date, version, and moderation status to production records.
- Preserve stable `id` values when editing the explanatory wording or difficulty. If answer/prompt semantics change, issue a new ID.
- Licensed online content must carry attribution. Never silently import noncommercial content into an ad-supported app.

### Validation

Run `python tools/validate_questions.py`. It checks category membership, ID and prompt uniqueness, exactly four different answer options, difficulty, and explanations. **It does not verify factual correctness, diversity, editorial status, or semantic uniqueness.**

To regenerate the original automatically assembled question pack: `python tools/build_question_bank.py` (requires `countryinfo`, `pycountry`, `rdkit`). Regeneration can change membership of the 1,000-item subset; freeze the approved JSON and IDs for live releases instead of blindly rebuilding it.
