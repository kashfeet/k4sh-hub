import streamlit as st
import json, base64, hashlib, uuid, difflib, csv, io, urllib.parse, datetime, re, secrets, string, math, statistics
from PIL import Image, ImageOps
from pypdf import PdfReader, PdfWriter
st.set_page_config(page_title="K4SH Hub",page_icon="⚡",layout="wide")
DEV=['Dev overview','JSON Studio','Base64','URL Codec','Text Diff','Hash Lab','UUID Generator','Color Lab','CSV to JSON','Text Inspector','Timestamp','Password Generator']
MODULES={'Home':['Home'],'Dev':DEV,'Convert':['Image converter','PDF merge','JSON to CSV'],'Aero':['Lift and drag','Atmosphere','Flight data'],'Data':['CSV explorer','Statistics'],'Forge':['Beam calculator','Spring calculator','Unit converter'],'Focus':['Task board','Study planner'],'Pulse':['Runtime information']}
st.markdown("""<style>.block-container{max-width:1200px;padding-top:2rem} [data-testid=stSidebar]{border-right:1px solid #303040} [data-testid=stMetric]{border:1px solid #303040;padding:14px;border-radius:12px}</style>""",unsafe_allow_html=True)
with st.sidebar:
    st.title('⚡ K4SH Hub'); st.caption('UTILITY SUITE / 1.0')
    module=st.radio('Workspace',list(MODULES))
    tool=st.selectbox('Tool',MODULES[module])
    st.divider(); st.caption('No paid APIs. Files and text are processed on the server. Avoid confidential inputs on public deployments.')
st.title(tool if tool!='Home' else 'One hub. Many tools.')
st.caption('K4SH / '+module.upper())
def output(value, name='output.txt', mime='text/plain'):
    st.code(value, language='json' if mime=='application/json' else 'text')
    st.download_button('Download result',value,file_name=name,mime=mime)

def parse_json(s):
    return json.loads(s,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('Invalid JSON constant: '+x)))

if tool=='Dev overview':
    st.write('A focused collection of everyday developer utilities. Choose a tool from the sidebar.')
    a,b,c=st.columns(3); a.metric('Utilities',len(DEV)-1); b.metric('Paid APIs',0); c.metric('Account required','No')
    for i in range(1,len(DEV),3):
        cols=st.columns(3)
        for col,t in zip(cols,DEV[i:i+3]):
            with col:
                with st.container(border=True):
                    st.subheader(t); st.caption('Available in the sidebar')
elif tool=='JSON Studio':
    raw=st.text_area('JSON',height=240,value='{"project":"K4SH Dev","version":1}')
    mode=st.radio('Format',['Pretty','Minified'],horizontal=True)
    if st.button('Process JSON'):
        try: output(json.dumps(parse_json(raw),ensure_ascii=False,indent=2 if mode=='Pretty' else None,separators=None if mode=='Pretty' else (',',':')),'formatted.json','application/json')
        except (ValueError,RecursionError) as e: st.error(str(e))
elif tool=='Base64':
    mode=st.radio('Operation',['Encode','Decode'],horizontal=True); raw=st.text_area('Input',height=200)
    if st.button('Convert'):
        try: output(base64.b64encode(raw.encode()).decode() if mode=='Encode' else base64.b64decode(raw.strip(),validate=True).decode('utf-8'))
        except (ValueError,UnicodeError) as e: st.error('Invalid Base64 or non-UTF-8 result: '+str(e))
elif tool=='URL Codec':
    mode=st.radio('Operation',['Encode','Decode'],horizontal=True); raw=st.text_area('Input')
    if st.button('Convert'): output(urllib.parse.quote(raw,safe='') if mode=='Encode' else urllib.parse.unquote(raw))
elif tool=='Text Diff':
    a,b=st.columns(2); old=a.text_area('Original',height=250); new=b.text_area('Modified',height=250)
    if st.button('Compare'):
        if len(old)+len(new)>100000: st.error('Limit: 100,000 combined characters.')
        else: output(''.join(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),fromfile='original',tofile='modified',lineterm='\n')) or 'No differences','changes.diff')
elif tool=='Hash Lab':
    raw=st.text_area('Text'); alg=st.selectbox('Algorithm',['sha256','sha512','sha3_256','blake2b'])
    if st.button('Hash'): output(hashlib.new(alg,raw.encode()).hexdigest())
    st.caption('Hashes are not encryption or suitable password storage by themselves.')
elif tool=='UUID Generator':
    count=st.slider('Quantity',1,100,5)
    if st.button('Generate'): output('\n'.join(str(uuid.uuid4()) for _ in range(count)))
elif tool=='Color Lab':
    color=st.color_picker('Choose color','#8b5cf6'); rgb=tuple(int(color[i:i+2],16) for i in (1,3,5)); st.write('HEX:',color); st.code(f'rgb{rgb}')
    def lum(c):
        v=[x/255 for x in c]; return sum(w*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for w,x in zip((.2126,.7152,.0722),v))
    l=lum(rgb); a,b=st.columns(2); a.metric('Contrast vs white',f'{1.05/(l+.05):.2f}:1'); b.metric('Contrast vs black',f'{(l+.05)/.05:.2f}:1')
elif tool=='CSV to JSON':
    raw=st.text_area('CSV',value='name,version\nK4SH Dev,1',height=200)
    if st.button('Convert'):
        try:
            if len(raw)>1000000: raise ValueError('Input too large')
            reader=csv.DictReader(io.StringIO(raw)); headers=reader.fieldnames or []
            if not headers or len(set(headers))!=len(headers): raise ValueError('Missing or duplicate headers')
            rows=list(reader)
            if any(None in r or None in r.values() for r in rows): raise ValueError('Inconsistent column counts')
            output(json.dumps(rows,ensure_ascii=False,indent=2),'data.json','application/json')
        except (ValueError,csv.Error) as e: st.error(str(e))
elif tool=='Text Inspector':
    raw=st.text_area('Text',height=250); a,b,c,d=st.columns(4); a.metric('Characters',len(raw)); b.metric('Words',len(raw.split())); c.metric('Lines',len(raw.splitlines())); d.metric('UTF-8 bytes',len(raw.encode()))
elif tool=='Timestamp':
    raw=st.text_input('Unix timestamp in seconds',str(int(datetime.datetime.now(datetime.timezone.utc).timestamp())))
    if st.button('Convert to UTC'):
        try: output(datetime.datetime.fromtimestamp(float(raw),datetime.timezone.utc).isoformat())
        except (ValueError,OverflowError,OSError) as e: st.error(str(e))
elif tool=='Password Generator':
    st.warning('For practice only on public deployments. Generate real account passwords in a trusted local password manager.')
    n=st.slider('Length',16,64,24)
    if st.button('Generate sample'): output(''.join(secrets.choice(string.ascii_letters+string.digits+'!@#$%^&*') for _ in range(n)))
elif tool=='Home':
    st.write('Developer utilities, file conversion, educational engineering, data analysis and productivity in one workspace.')
    a,b,c=st.columns(3); a.metric('Workspaces',len(MODULES)-1); b.metric('Tools',sum(len(v) for v in MODULES.values())-2); c.metric('Paid APIs',0)
    for name,tools in list(MODULES.items())[1:]:
        with st.container(border=True):
            st.subheader(name); st.write(' · '.join(tools))
elif tool=='Image converter':
    f=st.file_uploader('Image (max 10 MB)',type=['png','jpg','jpeg','webp']); fmt=st.selectbox('Output format',['PNG','JPEG','WEBP']); width=st.number_input('Maximum width',1,4096,1200)
    if f and st.button('Convert image'):
        try:
            if f.size>10_000_000: raise ValueError('File too large')
            with Image.open(f) as im:
                if im.width*im.height>16_000_000: raise ValueError('Image exceeds 16 megapixels')
                im=ImageOps.exif_transpose(im); im.thumbnail((width,4096)); im=im.convert('RGB' if fmt=='JPEG' else 'RGBA'); buf=io.BytesIO(); im.save(buf,format=fmt); st.image(buf.getvalue()); st.download_button('Download image',buf.getvalue(),'converted.'+fmt.lower(), 'image/'+fmt.lower())
        except Exception as e: st.error(str(e))
elif tool=='PDF merge':
    files=st.file_uploader('PDF files in merge order',type=['pdf'],accept_multiple_files=True)
    if files and st.button('Merge PDFs'):
        try:
            if len(files)>10 or sum(f.size for f in files)>20_000_000: raise ValueError('Maximum 10 files / 20 MB total')
            writer=PdfWriter(); count=0
            for f in files:
                r=PdfReader(f)
                if r.is_encrypted: raise ValueError('Encrypted PDF unsupported')
                count+=len(r.pages)
                if count>200: raise ValueError('Maximum 200 pages')
                for page in r.pages: writer.add_page(page,excluded_keys=['/Annots','/AA'])
            b=io.BytesIO(); writer.write(b); st.download_button('Download merged PDF',b.getvalue(),'merged.pdf','application/pdf')
        except Exception as e: st.error(str(e))
elif tool=='JSON to CSV':
    raw=st.text_area('Array of objects','[{"name":"K4SH","version":1}]')
    if st.button('Convert'):
        try:
            if len(raw)>1_000_000: raise ValueError('Input too large')
            rows=parse_json(raw)
            if not isinstance(rows,list) or not rows or not all(isinstance(r,dict) for r in rows): raise ValueError('Expected nonempty array of objects')
            keys=list(dict.fromkeys(k for r in rows for k in r)); b=io.StringIO(); w=csv.DictWriter(b,fieldnames=keys); w.writeheader(); w.writerows({k:("'"+str(v) if str(v).startswith(('=','+','-','@','\t','\r')) else v) for k,v in r.items()} for r in rows); output(b.getvalue(),'data.csv','text/csv')
        except Exception as e: st.error(str(e))
elif tool=='Lift and drag':
    st.info('Educational calculation only, not for real aircraft design.')
    v=st.slider('Speed (m/s)',0,150,65); area=st.slider('Wing area (m²)',1,100,16); rho=st.number_input('Density (kg/m³)',0.01,2.0,1.225); cl=st.slider('Lift coefficient',0.,2.,.6); cd=st.slider('Drag coefficient',0.,1.,.04); q=.5*rho*v*v; a,b=st.columns(2); a.metric('Lift (N)',f'{q*area*cl:,.1f}'); b.metric('Drag (N)',f'{q*area*cd:,.1f}'); st.line_chart({'Lift (N)':[.5*rho*x*x*area*cl for x in range(151)],'Drag (N)':[.5*rho*x*x*area*cd for x in range(151)]},x_label='Speed (m/s)')
elif tool=='Atmosphere':
    h=st.slider('Altitude (m)',0,11000,1000); t=288.15-.0065*h; p=101325*(t/288.15)**5.25588; st.metric('Temperature (°C)',f'{t-273.15:.2f}'); st.metric('Pressure (Pa)',f'{p:.0f}'); st.metric('Density (kg/m³)',f'{p/(287.05*t):.4f}'); st.caption('Standard troposphere approximation; educational only.')
elif tool in ['CSV explorer','Flight data','Statistics']:
    st.caption('Upload ordinary CSV data or recorded/simulated flight data. No live flight guidance.')
    f=st.file_uploader('CSV',type=['csv'])
    try:
        if f:
            if f.size>2_000_000: raise ValueError('Maximum 2 MB')
            rows=list(csv.DictReader(io.StringIO(f.getvalue().decode('utf-8-sig'))))
        else: rows=[{'time':str(i),'value':str(i*i)} for i in range(20)]
        if not rows or len(rows)>20000 or None in rows[0]: raise ValueError('Expected 1–20,000 valid rows')
        st.dataframe(rows[:1000]); col=st.selectbox('Numeric column',list(rows[0])); vals=[]
        for r in rows:
            try:
                x=float(r[col]);
                if math.isfinite(x): vals.append(x)
            except (ValueError,TypeError): pass
        if vals:
            a,b,c=st.columns(3); a.metric('Mean',f'{statistics.mean(vals):.3g}'); b.metric('Median',f'{statistics.median(vals):.3g}'); c.metric('Valid values',len(vals)); st.line_chart(vals[:5000]); st.caption('Chart shows valid values in row order, up to 5,000.')
        else: st.warning('No finite numeric values')
    except Exception as e: st.error(str(e))
elif tool=='Beam calculator':
    st.info('Idealized simply supported beam with central point load. Educational only, not structural design advice.')
    f=st.number_input('Load (N)',0.,100000.,100.); l=st.number_input('Span (m)',.01,20.,1.); e=st.number_input('Young modulus (GPa)',.01,500.,200.); i=st.number_input('Second moment (m⁴)',1e-12,1.,1e-6,format='%.12f'); st.metric('Maximum moment (N·m)',f'{f*l/4:.3g}'); st.metric('Ideal deflection (mm)',f'{1000*f*l**3/(48*e*1e9*i):.3g}')
elif tool=='Spring calculator':
    k=st.number_input('Spring constant (N/m)',0.,100000.,100.); x=st.number_input('Displacement (m)',0.,10.,.1); st.metric('Force (N)',f'{k*x:.3g}'); st.metric('Elastic energy (J)',f'{.5*k*x*x:.3g}'); st.caption('Ideal linear spring model.')
elif tool=='Unit converter':
    groups={'Length':{'m':1,'cm':.01,'mm':.001,'km':1000,'ft':.3048,'in':.0254},'Mass':{'kg':1,'g':.001,'lb':.45359237},'Speed':{'m/s':1,'km/h':1/3.6,'mph':.44704,'knots':.514444444},'Pressure':{'Pa':1,'kPa':1000,'bar':100000,'psi':6894.757}}
    g=groups[st.selectbox('Quantity',list(groups))]; a=st.selectbox('From',list(g)); b=st.selectbox('To',list(g),index=1); n=st.number_input('Value',value=1.); st.metric('Result',f'{n*g[a]/g[b]:.8g} {b}')
elif tool in ['Task board','Study planner']:
    key='tasks_'+tool; tasks=st.session_state.setdefault(key,[]); st.caption('Session-only storage; export before closing.')
    with st.form('add_task'):
        text=st.text_input('Task',max_chars=200); minutes=st.number_input('Estimated minutes',5,240,30); add=st.form_submit_button('Add')
    if add and text.strip() and len(tasks)<100: tasks.append({'task':text.strip(),'minutes':minutes,'done':False})
    for idx,t in enumerate(tasks): t['done']=st.checkbox(f"{t['task']} ({t['minutes']} min)",value=t['done'],key=f'{key}_{idx}')
    st.metric('Remaining minutes',sum(t['minutes'] for t in tasks if not t['done'])); st.download_button('Export tasks',json.dumps(tasks,indent=2),'tasks.json');
    if st.button('Clear tasks'): st.session_state[key]=[]; st.rerun()
elif tool=='Runtime information':
    import platform, os
    st.caption('Information about the machine running Streamlit, not necessarily your device.'); st.write({'Python':platform.python_version(),'OS':platform.system(),'Logical CPUs':os.cpu_count()})
