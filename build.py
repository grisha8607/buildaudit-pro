from engine import scan
import openpyxl,glob,json,pathlib
data={}
for f in ['AURELIA-840-R03.xlsx','PRIME-280-R03.xlsx']:
 w=openpyxl.load_workbook(f,data_only=True)
 data[f]={s:list(w[s].values) for s in ['Summary','Rooms','Ground','Materials','BOQ'] if s in w}
 data[f]["scan"]=scan(open(f,"rb").read())
pathlib.Path('BuildAudit.html').write_text(pathlib.Path('source.html').read_text().replace('/*MORE*/',pathlib.Path('more.js').read_text()).replace('/*BOOKS*/',json.dumps(data,default=str).replace('</','<\\/')))
