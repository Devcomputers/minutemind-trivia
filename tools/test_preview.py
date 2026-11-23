from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import threading
from functools import partial
html=Path('/mnt/data/MinuteMind_Playable_Preview.html')
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler, directory=str(html.parent)))
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True, executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':450,'height':850})
    errors=[]
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.set_content(html.read_text(encoding='utf-8'),wait_until='load')
    page.evaluate('''() => {const mem={}; storage.get=(k,d)=>mem[k]??d;storage.set=(k,v)=>{mem[k]=JSON.parse(JSON.stringify(v))}}''')
    assert page.locator('.hero').count()==1
    assert page.evaluate('base.length')==8000
    # The browser must reserve questions immediately and carry seen IDs across reloads.
    all_ids=[]
    for n in range(8):
        page.evaluate("async () => await start('Category','Science')")
        ids=page.evaluate('state.round.map(q => q.id)')
        assert len(ids)==10,ids
        all_ids.extend(ids)
        if n==4:
            assert page.evaluate("storage.get('seen_v2',[]).length") == 50
    assert len(set(all_ids))==80,f'duplicate seen ID after 8 category rounds: {80-len(set(all_ids))}'
    assert len(page.evaluate("storage.get('seen_v2',[]).filter(id=>id.startsWith('science-'))"))==80
    # A cross-category quick round must not reuse seen items either.
    page.evaluate("async () => await start('Quick')")
    general_ids=page.evaluate('state.round.map(q => q.id)')
    assert len(set(general_ids))==10
    assert set(general_ids).isdisjoint(set(all_ids))
    # No questions repeated inside a category round after exhaustion.
    seen=set(all_ids)
    for n in range(92):
        page.evaluate("async () => await start('Category','Science')")
        ids=page.evaluate('state.round.map(q => q.id)')
        assert len(ids)==len(set(ids))==10
        if n<90: # 80 already consumed; 900 more, 20 remain
            assert seen.isdisjoint(ids)
        seen.update(ids)
    assert not errors,errors
    print('PASS: HTML loads, exactly 8,000 content items, ten-question rounds, no repeats before category exhaustion, no JS errors. Storage persistence after actual reload unverified in this browser environment.')
    browser.close()
server.shutdown()
