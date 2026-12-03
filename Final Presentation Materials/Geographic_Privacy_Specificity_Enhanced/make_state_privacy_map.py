from pathlib import Path
import csv,json,html
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Rectangle
from matplotlib.colors import LinearSegmentedColormap,Normalize,to_hex
from matplotlib.cm import ScalarMappable
from matplotlib.backends.backend_pdf import PdfPages
from shapely.geometry import Polygon as SP
P=Path(__file__).parent
rows=list(csv.DictReader((P/'state_privacy_percentages.csv').open())); shapes=json.loads((P/'state_shapes.json').read_text()); D={r['code']:r for r in rows}
navy='#002B55'; gold='#D49B00'; gray='#AEB8C4'; cmap=LinearSegmentedColormap.from_list('emory',['#E8F2FA','#A5C9E4','#4C8CBF','#002B55'])
metrics=[('pct_categories_named','PII specificity (%)',35,'percent'),('mean_named_categories','Average PII categories named',10,'average_count'),('pct_docs_naming_any_pii','Reviewed documents naming any PII (%)',100,'any_pii')]
small=['VT','NH','MA','RI','CT','NJ','DE','MD','DC']
def val(r,k): return float(r[k]) if r['reviewed_n']!='0' and r[k] else None
def fmt(v,k): return 'NA' if v is None else f'{v:.1f}'+('%' if k.startswith('pct') else '')
def center(ab):
    ps=[SP(list(zip(x,y))) for x,y in shapes[ab] if len(x)>3]; p=max(ps,key=lambda p:p.area).representative_point(); return p.x,p.y

def draw(k,title,maxv):
    fig=plt.figure(figsize=(16,9),facecolor='white'); fig.text(.04,.94,'Geographic variation in K–12 AI privacy specificity',fontsize=25,weight='bold',color=navy); fig.text(.04,.895,title+' • State-level averages across reviewed privacy excerpts',fontsize=15,color='#42566b')
    ax=fig.add_axes([.025,.17,.66,.69]); ax.set_aspect('equal'); ax.set_xlim(2,82); ax.set_ylim(5,79); ax.axis('off')
    for ab,parts in shapes.items():
        v=val(D[ab],k); color=gray if v is None else cmap(v/maxv)
        for x,y in parts:
            if len(x)>2: ax.add_patch(Polygon(list(zip(x,y)),facecolor=color,edgecolor=gold if ab=='GA' else 'white',linewidth=1.6 if ab=='GA' else .65))
        if ab not in small:
            x,y=center(ab); ax.text(x,y,ab+'\n'+fmt(v,k),ha='center',va='center',fontsize=8.5,weight='bold',color='white' if v is not None and v/maxv>.52 else navy,linespacing=1.05)
    fig.text(.69,.84,'NORTHEAST & SMALL JURISDICTIONS',fontsize=10,weight='bold',color=navy)
    for i,ab in enumerate(small):
        r=D[ab]; y=.802-i*.031; v=val(r,k); fig.add_artist(Rectangle((.69,y-.003),.012,.018,transform=fig.transFigure,facecolor=gray if v is None else cmap(v/maxv),edgecolor='none')); fig.text(.71,y,r['state'],fontsize=10,color=navy); fig.text(.96,y,fmt(v,k),ha='right',fontsize=10,weight='bold',color=navy)
    fig.text(.69,.48,'SAMPLE COVERAGE',weight='bold',fontsize=12,color=navy); fig.text(.69,.432,'184 / 205',fontsize=25,weight='bold',color=navy); fig.text(.84,.44,'documents reviewed',fontsize=10,color=navy); fig.text(.69,.393,'49 / 51 jurisdictions with usable excerpts',fontsize=11,color=navy)
    g=D['GA']; fig.text(.69,.33,'GEORGIA  |  LOCAL SPOTLIGHT',fontsize=12,weight='bold',color=navy); fig.text(.69,.275,f'{val(g,k):.2f}'+('%' if k.startswith('pct') else ''),fontsize=30,weight='bold',color=navy); fig.text(.69,.235,f"{g['reviewed_n']} reviewed documents • {float(g['mean_named_categories']):.2f} / 29 categories",fontsize=11,color=navy)
    cax=fig.add_axes([.08,.135,.49,.025]); cb=fig.colorbar(ScalarMappable(norm=Normalize(0,maxv),cmap=cmap),cax=cax,orientation='horizontal'); cb.outline.set_visible(False); cb.ax.tick_params(labelsize=10); fig.add_artist(Rectangle((.60,.135),.018,.025,transform=fig.transFigure,facecolor=gray)); fig.text(.625,.139,'NA',fontsize=10,color=navy)
    fig.text(.04,.08,'NA = no usable excerpt (Kansas, Nebraska); 0 = reviewed but no tracked category named. Gold outline = Georgia.',fontsize=11,color=navy); fig.text(.04,.045,'Source: AIDataLab-Fall2026, pii_and_tools_by_document.csv. Unequal sample sizes; specificity is not a measure of privacy protection strength.',fontsize=10,color='#42566b'); return fig

def interactive():
    paths=[]
    for ab,parts in shapes.items():
        d=' '.join('M '+' L '.join(f'{x:.3f},{82-y:.3f}' for x,y in zip(xs,ys))+' Z' for xs,ys in parts if len(xs)>2); paths.append(f'<path id="s{ab}" data-code="{ab}" tabindex="0" d="{d}" stroke="{gold if ab=="GA" else "white"}" stroke-width="{.24 if ab=="GA" else .10}"/>')
    labels=[]
    for ab in shapes:
        if ab in small: continue
        x,y=center(ab); labels.append(f'<text x="{x}" y="{82-y}" id="l{ab}" text-anchor="middle" font-size="1.15" font-weight="bold" pointer-events="none">{ab}</text>')
    data=json.dumps(D); pal=json.dumps([to_hex(cmap(i/255)) for i in range(256)])
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>K–12 Privacy Explorer</title><style>body{font:16px system-ui;color:#002b55;margin:0;background:#f5f8fc}main{max-width:1200px;margin:auto;padding:24px}h1{margin-bottom:8px}section{background:white;padding:20px;border:1px solid #d5e0eb;border-radius:10px;margin:16px 0}.grid{display:grid;grid-template-columns:2fr 1fr;gap:20px}svg{width:100%;height:auto}path{cursor:pointer}path:hover,path:focus{stroke:#d49b00;stroke-width:.5;outline:none}select{padding:9px;font:inherit;max-width:100%}table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:7px;border-bottom:1px solid #ddd;text-align:left}button{cursor:pointer;color:#002b55;background:white;border:1px solid #b7c8da;padding:6px;margin:2px;border-radius:4px}@media(max-width:750px){.grid{grid-template-columns:1fr}main{padding:12px}}</style><main><h1>K–12 AI Privacy Explorer</h1><p>184 reviewed documents · 49 of 51 jurisdictions · 29 tracked PII categories</p><section><label>Metric <select id="metric"><option value="pct_categories_named">PII specificity (%)</option><option value="mean_named_categories">Average categories named</option><option value="pct_docs_naming_any_pii">Documents naming any PII (%)</option></select></label> <label>State <select id="state"></select></label><div class="grid"><div><svg viewBox="0 0 86 82">PATHS LABELS</svg><div style="height:12px;background:linear-gradient(to right,#e8f2fa,#a5c9e4,#4c8cbf,#002b55)"></div><p>0 <span id="max" style="float:right"></span></p><p>Gray = no usable excerpt. Gold = Georgia.</p><div id="small"></div></div><div><h2 id="name"></h2><div id="detail" aria-live="polite"></div><p>Click, hover, or select a jurisdiction to explore.</p></div></div></section><section><h2>All jurisdictions</h2><table><thead><tr><th>State</th><th>Reviewed n</th><th id="metrichead">Value</th></tr></thead><tbody id="table"></tbody></table></section><p>Source: AIDataLab-Fall2026 / PII and AI Tools. State and district documents combined. Specificity is not protection strength; sample sizes vary.</p></main><script>const D=DATA,P=PALETTE;const m=document.querySelector('#metric'),s=document.querySelector('#state');const maxes={pct_categories_named:35,mean_named_categories:10,pct_docs_naming_any_pii:100};const format=(r,k)=>+r.reviewed_n===0?'NA':Number(r[k]).toFixed(2)+(k.startsWith('pct')?'%':'');for(const [a,r] of Object.entries(D)){s.add(new Option(r.state,a));}function show(a){s.value=a;let r=D[a];document.querySelector('#name').textContent=r.state;document.querySelector('#detail').innerHTML='<h1>'+format(r,m.value)+'</h1><p>Reviewed: '+r.reviewed_n+' / '+r.inventory_n+'</p><p>Average categories: '+format(r,'mean_named_categories')+' / 29</p><p>Specificity: '+format(r,'pct_categories_named')+'</p><p>Documents naming any PII: '+format(r,'pct_docs_naming_any_pii')+'</p><p>Excluded: '+r.excluded_n+'</p>';}function update(){let k=m.value,max=maxes[k];document.querySelector('#max').textContent=max+(k.startsWith('pct')?'%':'');document.querySelector('#metrichead').textContent=m.options[m.selectedIndex].text;for(let [a,r] of Object.entries(D)){let v=+r[k],p=document.querySelector('#s'+a),l=document.querySelector('#l'+a);p.setAttribute('fill',+r.reviewed_n===0?'#aeb8c4':P[Math.min(255,Math.round(v/max*255))]);if(l){l.setAttribute('fill',v/max>.52?'white':'#002b55');l.textContent=a+' '+format(r,k);l.setAttribute('font-size','0.94');}p.setAttribute('aria-label',r.state+' '+format(r,k));}document.querySelector('#table').innerHTML=Object.entries(D).map(([a,r])=>'<tr><td>'+r.state+'</td><td>'+r.reviewed_n+'</td><td>'+format(r,k)+'</td></tr>').join('');show(s.value);}for(let p of document.querySelectorAll('path')){p.addEventListener('click',()=>show(p.dataset.code));p.addEventListener('mouseenter',()=>show(p.dataset.code));p.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' ')show(p.dataset.code);});}for(let a of SMALL){let b=document.createElement('button');b.textContent=a;b.onclick=()=>show(a);document.querySelector('#small').append(b);}m.onchange=update;s.onchange=()=>show(s.value);s.value='GA';update();</script></html>'''
    for a,b in [('PATHS',''.join(paths)),('LABELS',''.join(labels)),('DATA',data),('PALETTE',pal),('SMALL',json.dumps(small))]: page=page.replace(a,b)
    (P/'us_privacy_specificity_interactive.html').write_text(page)
if __name__=='__main__':
    with PdfPages(P/'us_privacy_specificity_report.pdf') as pdf:
        for k,title,maxv,suffix in metrics:
            f=draw(k,title,maxv); f.savefig(P/f'us_privacy_specificity_{suffix}.png',dpi=300); f.savefig(P/f'us_privacy_specificity_{suffix}.svg'); pdf.savefig(f); plt.close(f)
        for subset in [rows[:26],rows[26:]]:
            f,ax=plt.subplots(figsize=(11,8.5)); ax.axis('off'); ax.set_title('State-level data | reviewed privacy excerpts',fontsize=18,color=navy,pad=15); t=ax.table(cellText=[[r['state'],r['reviewed_n'],r['inventory_n'],fmt(val(r,'pct_categories_named'),'pct_categories_named'),fmt(val(r,'mean_named_categories'),'mean_named_categories'),fmt(val(r,'pct_docs_naming_any_pii'),'pct_docs_naming_any_pii')] for r in subset],colLabels=['State / DC','Reviewed','Inventory','Specificity','Mean count','Any PII'],loc='center',cellLoc='left'); t.auto_set_font_size(False);t.set_fontsize(9);t.scale(1,1.4);pdf.savefig(f);plt.close(f)
    interactive()
