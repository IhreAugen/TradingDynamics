from pathlib import Path
import shutil,os
from playwright.sync_api import sync_playwright
O=Path(__file__).resolve().parent
with sync_playwright() as p:
 exe=os.environ.get('CHROME') or shutil.which('chromium') or shutil.which('google-chrome')
 b=p.chromium.launch(executable_path=exe,args=['--no-sandbox'])
 page=b.new_page()
 page.goto((O/'Dynamics.html').as_uri());page.emulate_media(media='print');page.evaluate('document.fonts.ready')
 print('Clearance to footer px:',page.evaluate("[...document.querySelectorAll('section')].map(s=>s.lastElementChild.getBoundingClientRect().top-s.lastElementChild.previousElementSibling.getBoundingClientRect().bottom)"))
 print('Wide elements:',page.evaluate("[...document.querySelectorAll('section *')].filter(s=>s.getBoundingClientRect().right>741).slice(0,8).map(x=>x.tagName+' '+x.innerText?.slice(0,15))"))
 page.pdf(path=str(O/'Dynamics.pdf'),print_background=True,prefer_css_page_size=True)
 b.close()
