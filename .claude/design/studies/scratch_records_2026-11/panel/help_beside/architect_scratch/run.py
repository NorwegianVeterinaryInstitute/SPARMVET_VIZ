import json
from playwright.sync_api import sync_playwright
S="tmpAI/panel/help_beside/architect_scratch/"; URL="http://localhost:8767"; out={}
POP=open(S+"pop.html").read()
def wait(p,t=60000): p.wait_for_function("()=>!document.documentElement.classList.contains('shiny-busy')",timeout=t)
INJ_POP="""(h)=>{const w=document.createElement('div');w.style.cssText='position:fixed;left:400px;top:200px;z-index:50;background:#fff;padding:10px';w.innerHTML=h;document.body.appendChild(w);window.__clicks=0;document.addEventListener('click',e=>{if(e.target.id==='pop_link'){e.preventDefault();window.__clicks++}},true)}"""
VIS="()=>Array.from(document.querySelectorAll('.popover.show')).map(t=>{const r=t.getBoundingClientRect();return {w:Math.round(r.width),h:Math.round(r.height)}})"
INJ_OC="""(w)=>{const d=document.createElement('div');d.id='oc1';d.className='offcanvas offcanvas-end';d.tabIndex=-1;d.setAttribute('data-bs-scroll','true');d.setAttribute('data-bs-backdrop','false');d.style.setProperty('--bs-offcanvas-width',w+'px');d.innerHTML='<div class="offcanvas-header"><h5>Help</h5><button class="btn-close" data-bs-dismiss="offcanvas"></button></div><div class="offcanvas-body">'+'<p>Long help text paragraph.</p>'.repeat(60)+'</div>';document.body.appendChild(d);window.__oc=new bootstrap.Offcanvas(d,{backdrop:false,scroll:true,keyboard:true});window.__oc.show()}"""
def info(p):
    return p.evaluate("""()=>{const r=e=>{if(!e)return null;const b=e.getBoundingClientRect();return {x:Math.round(b.x),w:Math.round(b.width)}};
     const oc=document.getElementById('oc1');return {oc:r(oc),ocshown:oc&&oc.classList.contains('show'),bodyOverflow:getComputedStyle(document.body).overflow,bodyCls:document.body.className,
     right:r(document.querySelector('#audit_sidebar')),rightAside:r(document.querySelector('aside.sidebar.sidebar-right, #audit_sidebar')),
     backdrop:document.querySelectorAll('.offcanvas-backdrop').length}}""")
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for (w,h) in ((1100,800),(1920,1080)):
        for touch in (False,True):
            ctx=b.new_context(viewport={"width":w,"height":h},has_touch=touch); p=ctx.new_page()
            p.goto(URL); p.wait_for_selector("#sidebar_nav",timeout=60000); wait(p); p.wait_for_timeout(1500)
            k=f"{w}_{'touch' if touch else 'mouse'}"
            p.evaluate(INJ_POP,POP); p.wait_for_timeout(500)
            btn=p.locator("#pop_btn")
            if touch: btn.tap()
            else: btn.click()
            p.wait_for_timeout(700); out[k+"_popover_open"]=p.evaluate(VIS)
            # move pointer/focus away: does it stay?
            if not touch:
                p.mouse.move(5,5); p.wait_for_timeout(800); out[k+"_popover_after_pointer_leaves"]=p.evaluate(VIS)
                # link inside clickable
                p.locator("#pop_link").click(); p.wait_for_timeout(300); out[k+"_link_clicks"]=p.evaluate("()=>window.__clicks")
            else:
                p.locator("#pop_link").tap(); p.wait_for_timeout(300); out[k+"_link_clicks"]=p.evaluate("()=>window.__clicks")
            # offcanvas, HOME exploration
            for mode in ("explore","audit"):
                if mode=="audit":
                    try:
                        p.get_by_text("Audit",exact=True).first.click(); wait(p); p.wait_for_timeout(1500)
                    except Exception as e: out[k+"_audit_click_err"]=str(e)[:80]
                p.evaluate(INJ_OC,420); p.wait_for_timeout(900)
                out[f"{k}_{mode}_oc"]=info(p)
                # page behind usable? click Gallery pill
                try:
                    if touch: p.locator("#sidebar_nav").get_by_text("Gallery").first.tap()
                    else: p.locator("#sidebar_nav").get_by_text("Gallery").first.click(timeout=4000)
                    wait(p); p.wait_for_timeout(1500)
                    out[f"{k}_{mode}_nav_works_with_oc"]=p.evaluate("()=>document.querySelector('#sidebar_nav .active')?.textContent.trim()")
                    out[f"{k}_{mode}_oc_still_open_after_space_change"]=p.evaluate("()=>document.getElementById('oc1').classList.contains('show')")
                except Exception as e: out[f"{k}_{mode}_nav_err"]=str(e)[:100]
                if mode=="audit" or True:
                    p.screenshot(path=S+f"oc_{k}_{mode}.png")
                p.evaluate("()=>{window.__oc.hide();document.getElementById('oc1').remove()}"); p.wait_for_timeout(500)
                if mode=="explore" :
                    p.locator("#sidebar_nav").get_by_text("Home").first.click(); wait(p); p.wait_for_timeout(1500)
            ctx.close()
    b.close()
json.dump(out,open(S+"out.json","w"),indent=1); print(json.dumps(out,indent=1))
