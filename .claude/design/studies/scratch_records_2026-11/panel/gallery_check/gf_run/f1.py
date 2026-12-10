import sys, json
from playwright.sync_api import sync_playwright
BASE="http://127.0.0.1:8741"
SH="/home/evezeyl/Documents/Insync/gdrive/OBSWORK/20_GITS/SPARMVET_VIZ/tmpAI/panel/gallery_check/gf_run"
out={}
def wait(page):
    page.wait_for_function("() => !document.documentElement.classList.contains('shiny-busy')", timeout=60000); page.wait_for_timeout(500)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True); ctx=b.new_context(viewport={"width":1600,"height":1100}); page=ctx.new_page()
    errs=[]; page.on("console", lambda m: errs.append(m.text) if m.type=="error" else None); page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(BASE); page.wait_for_selector("#sidebar_nav", timeout=60000); wait(page)
    out["nav_tabs"]=page.evaluate("() => [...document.querySelectorAll('#sidebar_nav a.nav-link')].map(a=>a.textContent.trim())")
    page.locator("#sidebar_nav a.nav-link", has_text="Gallery").first.click(); wait(page)
    page.wait_for_selector("#gallery_example_select", timeout=30000)
    page.wait_for_function("() => document.querySelector('#gallery_example_select').querySelectorAll('option').length>0"); 
    opts=page.eval_on_selector_all("#gallery_example_select option","e=>e.map(x=>x.value)")
    out["n_options"]=len(opts)
    out["banner"]=page.locator(".view-title-banner").inner_text()
    out["right_card"]=page.evaluate("() => { const c=[...document.querySelectorAll('.card')].find(c=>/Gallery Explorer/.test(c.innerText)); return c? c.innerText : null }")
    gh=page.locator("#sidebar_nav").locator("xpath=..").locator("a[href*='github.com']")
    out["github_btn_count"]=gh.count()
    if gh.count():
        out["github_href"]=gh.first.get_attribute("href"); out["github_target"]=gh.first.get_attribute("target")
        bb=gh.first.bounding_box(); nb=page.locator("#sidebar_nav").bounding_box(); out["github_box"]=bb; out["nav_box"]=nb
    page.screenshot(path=SH+"/gallery_home.png")
    results=[]
    for ex in opts[:3]:
        page.evaluate("id => Shiny.setInputValue('gallery_example_select', id)", ex); wait(page); page.wait_for_timeout(1500)
        links=page.evaluate("() => [...document.querySelectorAll('.gallery-guidance-styled a')].map(a=>({h:a.getAttribute('href'),t:a.getAttribute('target'),r:a.getAttribute('rel')}))")
        r={"ex":ex,"links":links}
        ext=page.locator(".gallery-guidance-styled a[href^='http']")
        if ext.count():
            url_before=page.url
            with ctx.expect_page(timeout=15000) as np:
                ext.first.click()
            new=np.value
            r["new_tab_url"]=new.url; r["pages"]=len(ctx.pages); r["app_url_same"]=(page.url==url_before)
            r["app_still_has_select"]=page.locator("#gallery_example_select").count()
            r["app_selected"]=page.evaluate("() => Shiny.shinyapp && document.querySelector('#gallery_example_select').value")
            new.close()
        results.append(r)
    out["examples"]=results
    out["console_errors"]=errs
    b.close()
print(json.dumps(out,indent=1,ensure_ascii=False))
