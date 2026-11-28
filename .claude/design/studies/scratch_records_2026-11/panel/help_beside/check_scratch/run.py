import json, sys
from playwright.sync_api import sync_playwright
S="tmpAI/panel/help_beside/check_scratch/"
URL="http://localhost:8765"
out={}
def wait(p,t=60000):
    p.wait_for_function("()=>!document.documentElement.classList.contains('shiny-busy')",timeout=t)
def openapp(b,w,h,**kw):
    ctx=b.new_context(viewport={"width":w,"height":h},**kw); p=ctx.new_page()
    p.goto(URL); p.wait_for_selector("#sidebar_nav",timeout=60000); wait(p); p.wait_for_timeout(1500)
    return ctx,p
def goto_ws(p,name):
    p.locator("#sidebar_nav").get_by_text(name).first.click(); wait(p); p.wait_for_timeout(2000)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    # JS facts
    ctx,p=openapp(b,1100,800)
    out["js"]=p.evaluate("""()=>({bootstrap:typeof window.bootstrap, ver:window.bootstrap&&bootstrap.Tooltip&&bootstrap.Tooltip.VERSION,
      Offcanvas:!!(window.bootstrap&&bootstrap.Offcanvas),Popover:!!(window.bootstrap&&bootstrap.Popover),Modal:!!(window.bootstrap&&bootstrap.Modal),
      jQuery:typeof window.jQuery, jqver:window.jQuery&&jQuery.fn.jquery, jqui:!!(window.jQuery&&jQuery.ui), draggable:!!(window.jQuery&&jQuery.fn.draggable)})""")
    out["nav_text"]=p.locator("#sidebar_nav").inner_text()
    out["docs_link_count"]=p.locator("a[href='/docs/index.html']").count()
    out["tooltip_candidates_home"]=p.evaluate("()=>({bs:document.querySelectorAll('[data-bs-toggle=tooltip]').length,title:document.querySelectorAll('[title]').length,bsorig:document.querySelectorAll('[data-bs-original-title]').length})")
    # injected non-backdrop modal test
    r=p.evaluate("""()=>{const d=document.createElement('div');d.className='modal';d.id='zz';d.innerHTML='<div class="modal-dialog"><div class="modal-content"><div class="modal-body">x</div></div></div>';document.body.appendChild(d);
      const m=new bootstrap.Modal(d,{backdrop:false,keyboard:true});m.show();return 1}""")
    p.wait_for_timeout(800)
    el=p.evaluate("()=>{const e=document.getElementById('zz');return {cls:e.className,bodyClass:document.body.className,overflow:getComputedStyle(document.body).overflow,backdrops:document.querySelectorAll('.modal-backdrop').length}}")
    out["inj_modal"]=el
    # click something behind: first nav link text
    try:
        p.locator("#sidebar_nav").get_by_text("Gallery").first.click(timeout=3000,force=False)
        out["inj_modal_click_behind"]="click ok"
    except Exception as e: out["inj_modal_click_behind"]="blocked: "+str(e)[:150]
    p.screenshot(path=S+"inj_modal_1100.png")
    ctx.close()
    for (w,h) in [(1100,800),(1920,1080)]:
        for ws in ["Home","Gallery"]:
            ctx,p=openapp(b,w,h)
            if ws!="Home": goto_ws(p,ws)
            k=f"{ws}_{w}"
            p.screenshot(path=S+f"{k}_before.png")
            p.locator("#btn_help_ws").click(); p.wait_for_selector(".modal.show",timeout=10000); p.wait_for_timeout(800)
            info=p.evaluate("""()=>{const m=document.querySelector('.modal.show .modal-dialog'),c=document.querySelector('.modal.show .modal-content'),bd=document.querySelector('.modal-backdrop');
              const r=c.getBoundingClientRect();const main=document.querySelector('.bslib-sidebar-layout > .main, main');const mr=main?main.getBoundingClientRect():null;
              return {modal:[r.x,r.y,r.width,r.height],win:[innerWidth,innerHeight],backdrop:bd?getComputedStyle(bd).opacity+'/'+getComputedStyle(bd).backgroundColor:null,
               bodyOverflow:getComputedStyle(document.body).overflow, bodyCls:document.body.className, main:mr?[mr.x,mr.width]:null,
               resize:getComputedStyle(c).resize, draggable:!!document.querySelector('.modal.show .ui-draggable'), contentScrollH:c.scrollHeight}}""")
            out[k+"_modal"]=info
            p.screenshot(path=S+f"{k}_modal.png")
            # click behind
            tgt=p.locator("#sidebar_nav").get_by_text("Gallery" if ws=="Home" else "Home").first
            try:
                tgt.click(timeout=2500); out[k+"_click_nav_behind"]="clicked"
            except Exception as e: out[k+"_click_nav_behind"]="blocked: "+str(e).split('\n')[0][:120]
            # raw mouse click at backdrop point
            still=p.locator(".modal.show").count(); out[k+"_modal_open_after_navclick"]=still
            if still:
                # wheel scroll test
                before=p.evaluate("()=>[document.scrollingElement.scrollTop, Array.from(document.querySelectorAll('*')).filter(e=>e.scrollHeight>e.clientHeight+20&&['auto','scroll'].includes(getComputedStyle(e).overflowY)).slice(0,5).map(e=>e.id||e.className)]")
                out[k+"_scrollables"]=before
                p.mouse.move(w-30,h-50); p.mouse.wheel(0,500); p.wait_for_timeout(300)
                out[k+"_scrollTop_after_wheel_on_backdrop"]=p.evaluate("()=>document.scrollingElement.scrollTop")
                # Escape
                p.keyboard.press("Escape"); p.wait_for_timeout(700)
                out[k+"_open_after_escape"]=p.locator(".modal.show").count()
            # reopen and test click outside, close button
            if not p.locator(".modal.show").count():
                p.locator("#btn_help_ws").click(); p.wait_for_selector(".modal.show"); p.wait_for_timeout(600)
            p.mouse.click(5,h-5); p.wait_for_timeout(700)
            out[k+"_open_after_outside_click"]=p.locator(".modal.show").count()
            if not p.locator(".modal.show").count():
                p.locator("#btn_help_ws").click(); p.wait_for_selector(".modal.show"); p.wait_for_timeout(600)
            p.locator(".modal.show .modal-footer button").first.click(); p.wait_for_timeout(700)
            out[k+"_open_after_close_btn"]=p.locator(".modal.show").count()
            # switch space while open: reopen, then try keyboard-less nav via JS click
            p.locator("#btn_help_ws").click(); p.wait_for_selector(".modal.show"); p.wait_for_timeout(500)
            p.evaluate("""()=>{const a=Array.from(document.querySelectorAll('#sidebar_nav a')).find(x=>x.textContent.includes('Test Lab'));a&&a.click()}""")
            wait(p); p.wait_for_timeout(1500)
            out[k+"_modal_open_after_js_space_switch"]=p.locator(".modal.show").count()
            ctx.close()
    # tooltips (HOME, 1920)
    ctx,p=openapp(b,1920,1080)
    cands=p.evaluate("()=>Array.from(document.querySelectorAll('[data-bs-toggle=tooltip],[data-bs-original-title]')).map(e=>(e.id||e.tagName+'.'+e.className).slice(0,60))")
    out["tooltip_elems_home_start"]=cands
    p.screenshot(path=S+"home_1920_start.png")
    ctx.close()
    # right panels
    for (w,h) in [(1100,800),(1920,1080)]:
        for ws in ["Gallery","Blueprint","Test Lab"]:
            ctx,p=openapp(b,w,h)
            try: goto_ws(p,ws)
            except Exception as e: out[f"{ws}_{w}_nav_err"]=str(e)[:150]
            k=f"right_{ws.replace(' ','')}_{w}"
            out[k]=p.evaluate("""()=>{const s=document.querySelector('#audit_sidebar');if(!s)return null;const r=s.getBoundingClientRect();const cs=getComputedStyle(s);
              return {rect:[r.x,r.width,r.height],display:cs.display,font:cs.fontSize,text:s.innerText.slice(0,200),cls:s.className}}""")
            p.screenshot(path=S+k+".png")
            ctx.close()
    b.close()
json.dump(out,open(S+"out.json","w"),indent=1,default=str)
print(json.dumps(out,indent=1,default=str))
