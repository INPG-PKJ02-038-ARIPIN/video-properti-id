"""Create retina title sheets in Chromium. No online fonts or dev server required."""
import os,base64,json,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
build=Path('build')
pub=build/'public'
pub.mkdir(exist_ok=True)
def data(file,mime):
    return 'data:'+mime+';base64,'+base64.b64encode(Path(file).read_bytes()).decode('ascii')
with sync_playwright() as p:
    binary=os.getenv('CHROME_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
    b=p.chromium.launch(executable_path=binary,headless=True,args=['--disable-dev-shm-usage'])
    page=b.new_page(viewport={'width':1440,'height':960},device_scale_factor=1.5)
    page.on('pageerror',lambda e:print(e,flush=True))
    page.set_content('<style>body{margin:0}</style><div id="root"></div>')
    for name,file,weight in [('title','dmserifdisplay','400'),('caption','manrope','800'),('pen','caveat','700')]:
        page.evaluate('async ([name,url,weight])=>{const font=new FontFace(name,"url("+url+")",{weight});document.fonts.add(await font.load())}',[name,data('assets/fonts/'+file+'.ttf','font/ttf'),weight])
    page.evaluate('url=>{window.brand=url}',data('assets/brand/brand.png','image/png') if Path('assets/brand/brand.png').is_file() else None)
    page.add_script_tag(path=str(build/'layers.js'))
    info={}
    for mode in ['head','text','note','end','button']:
        cells=page.evaluate('mode=>window.paint(mode)',mode)
        page.set_viewport_size({'width':1440,'height':cells[-1]['y']+cells[-1]['h']})
        page.screenshot(path=str(pub/(mode+'.png')),omit_background=True,timeout=120000)
        for c in cells:info[c['name']]=[mode,c['x'],c['y'],c['h']]
    b.close()
(build/'layout.json').write_text(json.dumps(info))
for im in Path('assets/photos').glob('*.jpg'):shutil.copyfile(im,pub/im.name)
shutil.copyfile('assets/fonts/manrope.ttf',pub/'manrope.ttf')
shutil.copyfile(build/'mix.wav',pub/'mix.wav')
