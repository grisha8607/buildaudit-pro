from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from html import escape
import re
from openpyxl import Workbook,load_workbook
from openpyxl.formula.tokenizer import Tokenizer
from openpyxl.styles import Font, PatternFill,Alignment
from openpyxl.utils import get_column_letter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4,landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, LongTable,TableStyle,Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors

ROOT=Path(__file__).resolve().parent
pdfmetrics.registerFont(TTFont('DV',str(ROOT/'vendor/DejaVuSans.ttf')))

def scan(raw):
    with ZipFile(BytesIO(raw)) as z:
        if sum(x.file_size for x in z.infolist())>65000000 or len(z.infolist())>3000:
            raise ValueError('XLSX expanded size limit')
    def book(data):
        return load_workbook(BytesIO(raw),data_only=data,keep_links=False)
    w=book(False)
    cache=book(True)
    result=[]
    count=0
    for s in w:
        def flag(code,ref,note):
            result.append(dict(sheet=s.title,n=ref,name=str(note)[:220],code=code))
        if s.sheet_state!='visible':
            flag(16,'—',s.sheet_state)
        for k,r in s.row_dimensions.items():
            if r.hidden: flag(17,str(k),'Row '+str(k))
        for k,r in s.column_dimensions.items():
            if r.hidden: flag(18,k,'Column '+k)
        for cell in s._cells.values():
            ref=cell.coordinate
            if cell.data_type=='e':
                flag(13,ref,cell.value)
            if cell.data_type!='f':continue
            count+=1
            f=str(cell.value)
            value=cache[s.title][ref]
            if value.data_type=='e':flag(13,ref,value.value+' '+f)
            elif value.value is None:flag(14,ref,f)
            try:
                for token in Tokenizer(f).items:
                    if token.subtype=='ERROR':
                        flag(13,ref,f);break
                    if token.subtype!='RANGE':continue
                    target=token.value
                    if '!' in target:
                        dest=target.rsplit('!',1)[0].strip("'").replace("''","'")
                        if '[' in dest:flag(15,ref,f);break
                        if ':' not in dest and dest.casefold() not in {x.casefold() for x in w.sheetnames}:
                            flag(13,ref,f);break
                    elif target.replace('$','').upper()==ref:
                        flag(19,ref,f);break
            except Exception:
                flag(20,ref,f)
    return dict(count=count,sheets=len(w.sheetnames),findings=result)

def report(payload,pdf):
    buf=BytesIO()
    if not pdf:
        w=Workbook()
        w.remove(w.active)
        for title,rows in payload['tables']:
            s=w.create_sheet(title)
            for i,row in enumerate(rows,1):
                for j,v in enumerate(row,1):
                    cell=s.cell(i,j,v)
                    if isinstance(v,str):cell.data_type='s'
                    if i==1:
                        cell.font=Font(name='Calibri',bold=True,color='FFFFFF')
                        cell.fill=PatternFill('solid',fgColor='075951')
                    elif i%2==0:cell.fill=PatternFill('solid',fgColor='EAF5F2')
                    if isinstance(v,float):cell.number_format='#,##0.00##'
                    cell.alignment=Alignment(wrap_text=True,vertical='center')
                s.row_dimensions[i].height=36
            for j in range(1,s.max_column+1):
                s.column_dimensions[get_column_letter(j)].width=55 if j==3 else 24
            s.auto_filter.ref=s.dimensions
            s.freeze_panes='A2'
        w.save(buf)
    else:
        doc=SimpleDocTemplate(buf,pagesize=landscape(A4),leftMargin=30,rightMargin=30,topMargin=48,bottomMargin=40)
        def par(v,size=8,color='#163239'):
            return Paragraph(escape(str('—' if v is None else v)[:350]),ParagraphStyle('row',fontName='DV',fontSize=size,leading=size*1.35,textColor=colors.HexColor(color)))
        story=[par(payload['title'],17),Spacer(0,12)]
        for label,rows in payload['tables']:
            story.extend([par(label,12),Spacer(0,5)])
            width=770/(len(rows[0])+1.6)
            tab=LongTable([[par(x,8,'#FFFFFF' if not i else '#17302F') for x in row] for i,row in enumerate(rows)],colWidths=[width*(2.6 if j==2 else 1) for j in range(len(rows[0]))],repeatRows=1)
            tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#075951')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#ECF5F3')]),('VALIGN',(0,0),(-1,-1),'TOP')]))
            story.extend([tab,Spacer(0,15)])
        def frame(c,d):
            c.setFont('DV',10);c.setFillColorRGB(.03,.34,.32)
            c.drawString(34,563,'BuildAudit Pro   /   '+payload['date'])
            c.drawRightString(806,20,str(d.page))
        doc.build(story,onFirstPage=frame,onLaterPages=frame)
    return buf.getvalue()
