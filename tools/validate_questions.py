#!/usr/bin/env python3
"""Question-bank lint that can run on any Python 3 installation."""
from pathlib import Path
import json
from collections import Counter

path = Path(__file__).resolve().parents[1] / 'app/src/main/assets/questions.json'
questions = json.loads(path.read_text(encoding='utf-8'))
allowed = {'World','Science','History','Technology','Nature','Sports','Film & TV','Everyday'}
ids, stems = set(), set()
for n, q in enumerate(questions,1):
    required = {'id','category','question','correct','incorrect','explanation','difficulty'}
    assert required <= q.keys(), f'Missing field on question {n}'
    assert q['category'] in allowed, f'Unknown category on question {n}'
    assert q['difficulty'] in {'easy','medium','hard'}, f'Invalid difficulty on question {n}'
    assert isinstance(q['incorrect'],list) and len(q['incorrect']) == 3
    vals = [q['correct'], *q['incorrect']]
    assert all(isinstance(v,str) and len(v.strip()) > 0 for v in vals)
    assert len({v.casefold().strip() for v in vals}) == 4, f'Duplicate options on question {n}'
    assert len(q['explanation'].strip()) >= 12, f'Explanation too short at {n}'
    assert q['id'] not in ids, f'Duplicate ID on question {n}'
    assert q['question'].casefold() not in stems, f'Duplicate stem on question {n}'
    ids.add(q['id']); stems.add(q['question'].casefold())
print(f'PASS: {len(questions)} unique questions across {len(allowed)} categories.')
print('Categories:', dict(Counter(q['category'] for q in questions)))
print('Note: this validator does not fact-check the answers.')
