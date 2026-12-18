import os,tempfile,threading,openpyxl,io
from pathlib import Path
from playwright.sync_api import sync_playwright
tmp=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=tmp.name
import server
from setup_samples import prepare
prepare()
http=server.ThreadingHTTPServer(('127.0.0.1',0),server.App)
threading.Thread(target=http.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1500,'height':1000})
 p.on('pageerror',lambda e:print('ERROR',e))
 p.on('dialog',lambda d:(print(d.message),d.dismiss()))
 p.goto('http://127.0.0.1:'+str(http.server_port))
 p.set_default_timeout(5000)
 print(p.evaluate('projects.map(p=>[p.total,p.issues.length])'))
 p.screenshot(path='../Audit2.png',full_page=True)
 p.evaluate('scene()')
 print(p.locator('#hint').inner_text())
 if p.locator('canvas').count():p.screenshot(path='../Scene2.png')
 p.evaluate("$('modal').close()")
 p.set_input_files("#glb","Reception.glb")
 p.wait_for_function("document.querySelector('canvas')?.width > 0")
 p.wait_for_timeout(650)
 print(p.locator("#hint").inner_text())
 p.screenshot(path="../Desk2.png")
 p.evaluate("$('modal').close();save()")
 p.wait_for_selector('dialog[open]')
 p.evaluate("$('modal').close();restore(1,true)")
 p.wait_for_selector('tbody tr')
 assert p.locator('tbody tr').count()==51
 p.evaluate('go(4)')
 for ext in ['xlsx','pdf']:
  with p.expect_download() as d:p.evaluate('exportFile("'+ext+'")')
  path=d.value.path()
  if ext=='xlsx':assert len(openpyxl.load_workbook(io.BytesIO(path.read_bytes()))['Items']['A'])==169
  else:assert path.read_bytes().startswith(b'%PDF')
 w=openpyxl.Workbook()
 for s in [w.active,w.create_sheet('B')]:
  s.append(['Description','Unit','Qty','Rate','Amount'])
  s.append(['Paint','m2',10,5,60])
  s.append(['Glue','kg',1,5,'=#REF!'])
 s.row_dimensions[2].hidden=True
 f=Path(tmp.name)/'sample.xlsx';w.save(f)
 p.evaluate("mode='new'")
 p.set_input_files('#file',f)
 p.check('#multi');p.evaluate('readRows()')
 print(p.evaluate('[P().rows.length,P().issues.map(i=>i.code)]'))
 assert p.evaluate('P().rows.length===4 && P().issues.some(i=>i.code===13)')
 p.evaluate('go(2);inspectIssue(0)')
 b.close()
