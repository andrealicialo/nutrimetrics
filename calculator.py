"""Deterministic adult anthropometry screening, not clinical diagnosis."""
import math

LIMITS = {'age': (20,78), 'weight': (25,350), 'height': (100,230), 'waist': (40,250), 'hip': (40,250), 'neck': (20,80), 'arm': (10,100), 'calf': (10,100), 'wrist': (8,35), 'previous': (25,350)}
REQUIRED = {'age','weight','height','waist','hip'}

def validate(raw):
    if not isinstance(raw, dict): raise ValueError('Expected a JSON object.')
    d = {}
    for key,(lo,hi) in LIMITS.items():
        v = raw.get(key)
        if v in (None,'') and key not in REQUIRED: d[key]=None; continue
        try:
            if isinstance(v,bool): raise ValueError()
            v=float(v)
        except (ValueError,TypeError,OverflowError): raise ValueError(f'Enter a valid {key}.') from None
        if not math.isfinite(v) or not lo<=v<=hi: raise ValueError(f'{key.title()} must be between {lo} and {hi}.')
        d[key]=v
    if not d['age'].is_integer(): raise ValueError('Age must be in completed years.')
    for key,choices in {'sex':('female','male'),'activity':('1.2','1.375','1.55','1.725','unknown'),'loss':('yes','no','unknown'),'acute':('yes','no','unknown'),'excluded':('yes','no','unknown')}.items():
        v=raw.get(key,'unknown')
        if v not in choices: raise ValueError(f'Invalid {key}.')
        d[key]=v
    if d['excluded']!='no': raise ValueError('This calculator requires confirmation of no pregnancy, major edema or significant fluid imbalance. Seek professional assessment otherwise.')
    if d['loss']=='yes' and d['previous'] is not None and d['previous']<=d['weight']: raise ValueError('Reported unintentional loss conflicts with the previous weight.')
    name=raw.get('name','')
    if not isinstance(name,str) or len(name)>100: raise ValueError('Use a patient label of up to 100 characters.')
    d['name']=name.strip()
    return d

def assess(raw):
    d=validate(raw); p=d['weight']; h=d['height']/100; c=d['waist']; k=d['hip']; a=d['age']; female=d['sex']=='female'; bmi=p/h**2; ratio=c/(100*h); whr=c/k
    rows=[]
    def add(group,name,value,unit,status,level,reference,interpretation,formula):
        rows.append(dict(group=group,name=name,value=value,unit=unit,status=status,level=level,reference=reference,interpretation=interpretation,formula=formula))
    def fmt(v,n=2): return f'{v:.{n}f}'
    A='Weight status'; B='Central adiposity'; C='Body composition'; D='Nutrition screening'; E='Energy estimates'
    cls,level=next((s,l) for limit,s,l in [(18.5,'Underweight','attention'),(25,'Reference range','reference'),(30,'Overweight','attention'),(35,'Obesity class I (BMI)','high'),(40,'Obesity class II (BMI)','high'),(float('inf'),'Obesity class III (BMI)','high')] if bmi<limit)
    add(A,'Body mass index (BMI)',fmt(bmi),'kg/m²',cls,level,'WHO adult BMI: <18.5; 18.5–<25; 25–<30; 30–<35; 35–<40; ≥40.','Weight relative to height; does not distinguish fat from lean tissue. Population and age may affect interpretation.','weight / height_m²')
    add(A,'Ponderal / triponderal index',fmt(p/h**3),'kg/m³','Complementary','neutral','No universal adult cutoff.','Weight relative to cubed height; higher values indicate more mass relative to stature.','weight / height_m³')
    add(A,'Reference weight interval',f'{18.5*h*h:.1f} to <{25*h*h:.1f}','kg','Reference only','neutral','BMI 18.5 to <25 (rounded boundaries).','Mathematical interval, not a personalized weight target.','18.5 × height_m² to <25 × height_m²')
    if d['wrist']: add(A,'Frame ratio',fmt(d['height']/d['wrist']),'','Complementary','neutral','No universal clinical cutoff.','Height relative to wrist circumference; not a direct skeletal measurement.','height_cm / wrist_cm')
    if bmi>=35: central,cl='Not classified','neutral'
    elif ratio>=.6: central,cl='High central adiposity','high'
    elif ratio>=.5: central,cl='Increased central adiposity','attention'
    elif ratio>=.4: central,cl='Reference range','reference'
    else: central,cl='Below reference range','neutral'
    add(B,'Waist-to-height ratio (WHtR)',fmt(ratio,3),'',central,cl,'NICE NG246: 0.40–<0.50; 0.50–<0.60; ≥0.60; adults with BMI <35.','Relative abdominal size; elevated values are associated with cardiometabolic risk, not a disease probability.','waist_cm / height_cm')
    threshold=.85 if female else .90; raised=whr>=threshold
    add(B,'Waist-to-hip ratio (WHR)',fmt(whr,3),'','Elevated' if raised else 'Below threshold','attention' if raised else 'reference',f'WHO reference threshold ≥{threshold:.2f}.','Relative abdominal versus hip circumference; an elevated ratio is associated with metabolic risk.','waist / hip')
    low,high=(80,88) if female else (94,102)
    wcstatus,wcl=('Substantially elevated','high') if c>=high else ('Elevated','attention') if c>=low else ('Below threshold','reference')
    add(B,'Waist circumference',fmt(c,1),'cm',wcstatus,wcl,f'WHO European-origin reference: ≥{low} / ≥{high} cm. Not universal.','Abdominal size; use population-specific thresholds where available.','Measured waist')
    for name,v,formula,meaning,ref in [
      ('Body roundness index (BRI)',364.2-365.5*math.sqrt(1-(ratio/math.pi)**2),'364.2 − 365.5 × sqrt(1 − (WHtR/π)²)','Higher values reflect greater relative abdominal roundness.','Thomas et al. (2013)'),
      ('A body shape index (ABSI)',(c/100)/(bmi**(2/3)*math.sqrt(h)),'waist_m / (BMI^(2/3) × sqrt(height_m))','Waist adjusted for BMI and height; risk interpretation needs population norms.','Krakauer & Krakauer (2012)'),
      ('Conicity index',(c/100)/(.109*math.sqrt(p/h)),'waist_m / (0.109 × sqrt(weight/height_m))','Higher values suggest greater central concentration relative to body size.','Valdez (1991)'),
      ('Abdominal volume index (AVI)',(2*c*c+.7*(c-k)**2)/1000,'(2 × waist² + 0.7 × (waist−hip)²) / 1000','Geometric proxy for abdominal size, not directly measured visceral fat.','Guerrero-Romero & Rodríguez-Morán (2003)'),
      ('Weight-adjusted waist index (WWI)',c/math.sqrt(p),'waist_cm / sqrt(weight)','Waist adjusted for body weight; higher values reflect greater relative waist size.','Park et al. (2018)')]:
        add(B,name,fmt(v,4 if 'ABSI' in name else 2),'','Complementary','neutral',ref+'; no universal clinical cutoff.',meaning,formula)
    rfm=(76 if female else 64)-20/ratio; deu=1.2*bmi+.23*a-(5.4 if female else 16.2); bai=k/h**1.5-18
    for name,v,formula,ref in [('Relative fat mass (RFM)',rfm,'(76 female / 64 male) − 20 × height_cm/waist_cm','Woolcott & Bergman (2018)'),('Deurenberg body fat',deu,'1.2 × BMI + 0.23 × age − (5.4 female / 16.2 male)','Deurenberg et al. (1991)'),('Body adiposity index (BAI)',bai,'hip_cm / height_m^1.5 − 18','Bergman et al. (2011)')]:
        ok=0<v<100
        add(C,name,fmt(v,1) if ok else 'N/A','%' if ok else '','Estimate' if ok else 'Outside model range','neutral',ref+'; no automatic clinical cutoff.','Indirect body fat estimate; accuracy varies by population and body type.' if ok else 'Nonphysical estimate; do not interpret.',formula)
    composition=None
    if 0<rfm<100:
        fm=p*rfm/100; ffm=p-fm; composition={'fat_percent':round(rfm,2),'fat_kg':round(fm,2),'lean_kg':round(ffm,2),'weight':p}
        for name,v,unit,formula,meaning in [('Fat mass (FM)',fm,'kg','weight × RFM / 100','Estimated mass of body fat.'),('Fat-free mass (FFM)',ffm,'kg','weight − FM','Includes water, bone, organs and muscle; not muscle mass alone.'),('Fat mass index (FMI)',fm/h**2,'kg/m²','FM / height_m²','Estimated fat mass relative to height.'),('Fat-free mass index (FFMI)',ffm/h**2,'kg/m²','FFM / height_m²','Estimated non-fat mass relative to height; cannot confirm sarcopenia.')]:
            add(C,name,fmt(v),unit,'Estimate','neutral','Derived from RFM; no validated cutoff for this implementation.',meaning,formula)
    else:
        for name in ('Fat mass (FM)','Fat-free mass (FFM)','Fat mass index (FMI)','Fat-free mass index (FFMI)'): add(C,name,'N/A','','Unavailable','neutral','Requires valid RFM.','Cannot calculate a reliable estimate.','Derived from RFM')
    loss=None if d['previous'] is None else 100*(d['previous']-p)/d['previous']
    if loss is not None:
        status='Not reported as unintentional' if d['loss']=='no' else 'Intent unknown' if d['loss']=='unknown' else 'Greater than 10% loss' if loss>10 else '5–10% loss' if loss>=5 else 'Less than 5% loss'
        add(D,'Weight change (3–6 months)',fmt(-loss,1),'%',status,'high' if d['loss']=='yes' and loss>10 else 'attention' if d['loss']=='yes' and loss>=5 else 'neutral','BAPEN weight loss component.','Negative change means loss; positive change means gain. Clinical meaning depends on intention and duration.','100 × (current − previous) / previous')
    else: add(D,'Weight change (3–6 months)','N/A','','Missing data','neutral','Previous weight required.','Cannot calculate change.','100 × (current − previous) / previous')
    loss_score=0 if d['loss']=='no' else (2 if loss>10 else 1 if loss>=5 else 0) if d['loss']=='yes' and loss is not None else None
    bmi_score=2 if bmi<18.5 else 1 if bmi<=20 else 0
    acute_score=None if d['acute']=='unknown' else 2 if d['acute']=='yes' else 0
    score=None if loss_score is None or acute_score is None else bmi_score+loss_score+acute_score
    must_status,ml=('Incomplete','neutral') if score is None else ('Low screening risk','reference') if score==0 else ('Medium screening risk','attention') if score==1 else ('High screening risk','high')
    add(D,'MUST score','N/A' if score is None else str(score),'points',must_status,ml,'BAPEN MUST: 0 low; 1 medium; ≥2 high. BMI: <18.5=2, 18.5–20=1, >20=0; unplanned loss <5%=0, 5–10%=1, >10%=2; acute effect=2.','Screening score, not a malnutrition diagnosis. Components: BMI '+str(bmi_score)+', loss '+str(loss_score if loss_score is not None else 'unknown')+', acute '+str(acute_score if acute_score is not None else 'unknown')+'.','BMI points + weight loss points + acute disease points')
    for key,name,meaning in [('arm','Mid-upper arm circumference','Indirect measure of arm tissue; no standalone malnutrition diagnosis.'),('calf','Calf circumference','May reflect peripheral muscle size; strength and function are required to assess sarcopenia.'),('neck','Neck circumference','Upper-body adiposity marker; not a standalone disease screen.')]:
        if d[key] is not None: add(D,name,fmt(d[key],1),'cm','Complementary','neutral','No universal cutoff used; age and population matter.',meaning,'Measured circumference')
    ger=10*p+625*h-5*a+(-161 if female else 5)
    add(E,'Resting energy expenditure (REE)',fmt(ger,0) if ger>0 else 'N/A','kcal/day','Estimate','neutral','Mifflin-St Jeor (1990).','Estimated energy used at rest; not a dietary prescription.','10 × weight + 6.25 × height_cm − 5 × age + sex constant')
    total=ger*float(d['activity']) if d['activity']!='unknown' and ger>0 else None
    add(E,'Total daily energy expenditure (TDEE)',fmt(total,0) if total is not None else 'N/A','kcal/day','Estimate' if total is not None else 'Unavailable','neutral','Approximate activity multipliers, not individualized measurement.','Estimated total expenditure; not a calorie target.','REE × activity factor')
    summary=[f'BMI classification: {cls}.',f'Waist-to-height classification: {central}. Waist-to-hip: {"elevated" if raised else "below reference threshold"}. Waist circumference: {wcstatus.lower()} using European-origin reference.',f'Malnutrition screening: {must_status}.']
    if score is not None and score>=2: summary.append('Arrange prompt professional nutrition assessment.')
    elif score==1: summary.append('Consider nutrition follow-up and repeat screening.')
    elif score is None: summary.append('Complete the missing screening questions; risk is not ruled out.')
    if level!='reference' or cl in ('attention','high') or raised or wcl!='reference': summary.append('Discuss anthropometric findings with a healthcare professional; clinical history and tests may be needed.')
    if a>=65: summary.append('Older adults require particular consideration of muscle function and age-specific nutritional context.')
    if (female and h<1.5) or (not female and h<1.6): summary.append('Short stature: Mexican BMI criteria may differ; this tool uses general adult WHO cutoffs.')
    summary.append('No cardiovascular, diabetes, sarcopenia or other disease probability is calculated. Body composition and energy estimates have individual uncertainty.')
    return {'profile':d,'rows':rows,'cards':[{'name':r['name'],'value':r['value'],'unit':r['unit'],'status':r['status'],'level':r['level']} for r in rows if r['name'] in ('Body mass index (BMI)','Waist-to-height ratio (WHtR)','Waist-to-hip ratio (WHR)','Waist circumference','MUST score')],'composition':composition,'summary':summary}
