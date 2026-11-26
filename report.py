"""Printable, English-language nutritional screening report."""
from io import BytesIO
from datetime import datetime, timezone
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, PageBreak, Flowable
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter

DISCLAIMER = 'Educational adult screening only. Not a medical diagnosis or validated clinical device. No disease probability is calculated.'
TEAL = colors.HexColor('#0f766e')
INK = colors.HexColor('#1e293b')
MUTED = colors.HexColor('#526477')
LINE = colors.HexColor('#dce5e9')
PALE = colors.HexColor('#f0f7f6')
GOLD = colors.HexColor('#d5a14d')
LEAN = colors.HexColor('#0d9488')
LEVELS = {'reference':'#15803d','attention':'#a16207','high':'#b91c1c','neutral':'#526477'}
W = 504

class CompositionChart(Flowable):
    def __init__(self, composition):
        super().__init__(); self.width=W; self.height=109; self.data=composition
    def draw(self):
        c=self.canv; d=self.data; pct=d['fat_percent']; x,y,r=61,54,42
        c.setLineWidth(13); c.setStrokeColor(LEAN); c.circle(x,y,r,stroke=1,fill=0)
        c.setStrokeColor(GOLD); c.arc(x-r,y-r,x+r,y+r,startAng=90,extent=-360*pct/100)
        c.setFillColor(INK); c.setFont('Helvetica-Bold',15); c.drawCentredString(x,y+1,f"{d['weight']:g} kg")
        c.setFillColor(MUTED); c.setFont('Helvetica',8); c.drawCentredString(x,y-12,'Body weight')
        for yy,col,label,kg,pc in [(77,GOLD,'Fat mass',d['fat_kg'],pct),(45,LEAN,'Fat-free mass',d['lean_kg'],100-pct)]:
            c.setFillColor(col); c.circle(139,yy+3,4,stroke=0,fill=1)
            c.setFillColor(INK); c.setFont('Helvetica',10); c.drawString(151,yy,label)
            c.setFont('Helvetica-Bold',12); c.drawRightString(500,yy,f'{kg:.2f} kg  /  {pc:.2f}%')
            c.setStrokeColor(LINE); c.setLineWidth(.5); c.line(151,yy-9,500,yy-9)
        c.setFillColor(MUTED); c.setFont('Helvetica',8); c.drawString(151,17,'Indirect estimate derived from relative fat mass (RFM).')


def make_report(result):
    buf=BytesIO(); d=result['profile']; stamp=datetime.now(timezone.utc).strftime('%d %b %Y')
    styles={
        'title':ParagraphStyle('title',fontName='Helvetica-Bold',fontSize=21,leading=24,textColor=INK,spaceAfter=5),
        'section':ParagraphStyle('section',fontName='Helvetica-Bold',fontSize=12,leading=15,textColor=TEAL,spaceBefore=12,spaceAfter=7,keepWithNext=True),
        'body':ParagraphStyle('body',fontName='Helvetica',fontSize=9.2,leading=13,textColor=INK,spaceAfter=5),
        'small':ParagraphStyle('small',fontName='Helvetica',fontSize=8,leading=11,textColor=MUTED,spaceAfter=3),
        'cell':ParagraphStyle('cell',fontName='Helvetica',fontSize=9,leading=12,textColor=INK),
        'head':ParagraphStyle('head',fontName='Helvetica-Bold',fontSize=8.5,leading=11,textColor=colors.white),
    }
    def p(s,style='body'): return Paragraph(escape(str(s)),styles[style])
    def val(v): return 'Not provided' if v is None else f'{v:g}' if isinstance(v,(int,float)) else str(v).capitalize()
    def label(k,v): return Paragraph(f'<font color="#526477" size="8">{escape(k)}</font><br/><b>{escape(val(v))}</b>',styles['cell'])
    def grid(fields):
        cells=[label(k,v) for k,v in fields]; cells += [p('','cell')]*((-len(cells))%3)
        t=Table([cells[i:i+3] for i in range(0,len(cells),3)],colWidths=[W/3]*3,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),PALE),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LEFTPADDING',(0,0),(-1,-1),9),('LINEBELOW',(0,0),(-1,-1),.5,colors.white)]));return t
    def status(r): return Paragraph(f'<font color="{LEVELS.get(r["level"],LEVELS["neutral"])}"><b>{escape(r["status"])}</b></font>',styles['cell'])
    def risk_table():
        data=[[p('INDICATOR','head'),p('RESULT','head'),p('CLASSIFICATION','head')]]
        names={'Body mass index (BMI)':'Body mass index (BMI)','Waist-to-height ratio (WHtR)':'Waist-to-height ratio','Waist-to-hip ratio (WHR)':'Waist-to-hip ratio','Waist circumference':'Waist circumference*','MUST score':'MUST score'}
        for r in result['cards']:
            data.append([p(names.get(r['name'],r['name']),'cell'),p((r['value']+' '+r['unit']).strip(),'cell'),status(r)])
        t=Table(data,colWidths=[190,104,210],repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),TEAL),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,PALE]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,1),(-1,-1),.4,LINE)]));return t
    story=[p('Nutritional assessment report','title'),p('ANTHROPOMETRIC SCREENING  /  '+stamp+' (UTC)','small'),Spacer(1,7),grid([('Patient label',d['name'] or 'Anonymous'),('Age (years)',d['age']),('Sex reference',d['sex']),('Weight (kg)',d['weight']),('Height (cm)',d['height']),('Waist / hip (cm)',f"{d['waist']:g} / {d['hip']:g}")]),p('01 / Risk profile','section'),risk_table(),Spacer(1,4),p('* Waist circumference uses a European-origin reference; thresholds vary by population. Screening categories are not disease probabilities.','small'),p('02 / Estimated body composition','section')]
    story.append(CompositionChart(result['composition']) if result['composition'] else p('Body composition estimate unavailable: RFM is outside its physical range.'))
    story.append(p('03 / Integrated nutritional findings','section'))
    story.extend(p(s) for s in result['summary'])
    story.append(p(DISCLAIMER,'small'))
    story.extend([PageBreak(),p('Detailed assessment','title'),p('INPUT MEASUREMENTS  /  METHODS & INTERPRETATION','small'),p('Additional measurements and screening inputs','section'),grid([('Neck (cm)',d['neck']),('Mid-upper arm (cm)',d['arm']),('Calf (cm)',d['calf']),('Wrist (cm)',d['wrist']),('Previous weight (kg)',d['previous']),('Unintentional loss',d['loss']),('Acute disease effect',d['acute']),('Activity factor',d['activity']),('Exclusion conditions',d['excluded'])])])
    group=None
    for r in result['rows']:
        block=[]
        if r['group']!=group:
            group=r['group'];block.append(p(group,'section'))
        header=Table([[Paragraph('<b>'+escape(r['name'])+'</b>',styles['cell']),Paragraph('<b>'+escape((r['value']+' '+r['unit']).strip())+'</b>',styles['cell']),status(r)]],colWidths=[230,106,168],hAlign='LEFT')
        header.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),PALE),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
        block.extend([header,Spacer(1,4),p(r['interpretation']),p('Reference: '+r['reference'],'small'),p('Formula: '+r['formula'],'small'),Spacer(1,5)])
        story.append(KeepTogether(block))
    story.extend([p('Important limitations','section'),p(DISCLAIMER),p('References: WHO waist and waist-hip ratio (2011); NICE NG246; BAPEN MUST; Woolcott & Bergman (2018); Deurenberg et al. (1991); Mifflin et al. (1990). Additional citations and scope are listed in the application documentation.','small')])
    def page(canvas,doc):
        canvas.saveState();canvas.setFillColor(TEAL);canvas.roundRect(48,738,28,28,5,fill=1,stroke=0)
        canvas.setStrokeColor(colors.white);canvas.setLineWidth(1.5);path=canvas.beginPath();path.moveTo(52,752);path.lineTo(58,752);path.lineTo(61,759);path.lineTo(65,745);path.lineTo(68,752);path.lineTo(72,752);canvas.drawPath(path)
        canvas.setFillColor(TEAL);canvas.setFont('Helvetica-Bold',20);canvas.drawString(85,750,'NutriMetrics')
        canvas.setFillColor(MUTED);canvas.setFont('Helvetica',8);canvas.drawString(86,738,'STORY RANK / HEALTH ANALYTICS');canvas.drawRightString(564,750,'ADULT SCREENING')
        canvas.setStrokeColor(TEAL);canvas.setLineWidth(1);canvas.line(48,727,564,727)
        canvas.setStrokeColor(LINE);canvas.line(48,43,564,43);canvas.setFillColor(MUTED);canvas.setFont('Helvetica',8);canvas.drawString(48,29,'STORY RANK  /  storyrankapp.com');canvas.drawRightString(564,29,f'Page {doc.page}');canvas.restoreState()
    SimpleDocTemplate(buf,pagesize=letter,leftMargin=48,rightMargin=48,topMargin=78,bottomMargin=55,title='NutriMetrics nutritional assessment report').build(story,onFirstPage=page,onLaterPages=page)
    buf.seek(0);return buf
