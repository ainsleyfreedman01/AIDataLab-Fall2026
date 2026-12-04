from pathlib import Path
import csv,json,html,re
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Rectangle
from matplotlib.colors import LinearSegmentedColormap,Normalize,to_hex
from matplotlib.cm import ScalarMappable
from matplotlib.backends.backend_pdf import PdfPages
from shapely.geometry import Polygon as SP
from shapely.ops import polylabel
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

def interactive(output_name='us_privacy_specificity_interactive.html'):
    target=P/output_name
    policy_docs=None
    data_rows=D
    if output_name != 'us_privacy_specificity_interactive.html':
        previous=target.read_text()
        decoder=json.JSONDecoder()
        policy_docs=decoder.raw_decode(previous[re.search(r'const policyDocs\s*=\s*',previous).end():])[0]
        data_rows=decoder.raw_decode(previous[re.search(r'const D\s*=\s*',previous).end():])[0]
    map_shapes=dict(shapes)
    # Enlarge Hawaii's inset without changing the bundled geographic data.
    map_shapes['HI']=[([45+(x-50.185)*3 for x in xs],
                      [12+(y-10.317)*3 for y in ys]) for xs,ys in shapes['HI']]
    paths=[]
    for ab,parts in map_shapes.items():
        d=' '.join('M '+' L '.join(f'{x:.3f},{82-y:.3f}' for x,y in zip(xs,ys))+' Z' for xs,ys in parts if len(xs)>2); paths.append(f'<path id="s{ab}" data-code="{ab}" tabindex="0" d="{d}" stroke="{gold if ab=="GA" else "white"}" stroke-width="{.24 if ab=="GA" else .10}"/>')
    labels=[]
    for ab in map_shapes:
        if ab in small: continue
        if ab == 'HI':
            labels.append('<text x="57" y="70" id="lHI" text-anchor="start" font-size="1.4" font-weight="bold" fill="#002b55" pointer-events="none"><tspan x="57" y="70" class="state-code">Hawaii</tspan><tspan x="57" y="72" class="state-value"></tspan></text>')
            continue
        polygon=max((SP(list(zip(x,y))) for x,y in map_shapes[ab] if len(x)>3),key=lambda p:p.area)
        point=polygon.centroid
        if not polygon.contains(point):
            point=polylabel(polygon,tolerance=.05)
        fallback=polylabel(polygon,tolerance=.05)
        x,y=point.x,82-point.y
        labels.append(f'<text x="{x}" y="{y}" data-fallback-x="{fallback.x}" data-fallback-y="{82-fallback.y}" id="l{ab}" text-anchor="middle" font-weight="bold" pointer-events="none"><tspan x="{x}" class="state-code">{ab}</tspan><tspan x="{x}" class="state-value"></tspan></text>')
    data=json.dumps(data_rows); pal=json.dumps([to_hex(cmap(i/255)) for i in range(256)])
    page=(P/'privacy_explorer_template.html').read_text()
    if policy_docs is not None:
        source_ui='''<div id="policySources">
          <h3>Policy documents &amp; sources</h3>
          <label>Policy level <select id="policyLevel"><option value="all">All levels</option><option value="state">State level</option><option value="district">District level</option></select></label>
          <p id="sourceCount" aria-live="polite"></p><div id="sourceList"></div>
          <small>Links open reviewed privacy excerpt PDFs on GitHub, not necessarily complete original policies. Internet access is required to open PDFs.</small>
        </div>'''
        source_script=r'''const policyDocs=SOURCE_DATA;
const policyLevel=document.querySelector('#policyLevel');
function renderSources(code) {
  const all=policyDocs[D[code].state] || [];
  const selected=all.filter(d => policyLevel.value==='all' || d.level===policyLevel.value);
  const list=document.querySelector('#sourceList');
  list.replaceChildren();
  document.querySelector('#sourceCount').textContent=selected.length+' of '+all.length+' reviewed PDF documents';
  if (!selected.length) {
    const message=document.createElement('p');
    message.textContent=all.length ? 'No reviewed PDFs at this policy level.' : 'No usable privacy excerpt was available for this jurisdiction.';
    list.append(message);
  }
  for (const d of selected) {
    const card=document.createElement('article'), link=document.createElement('a');
    link.href='https://github.com/ainsleyfreedman01/AIDataLab-Fall2026/blob/main/Privacy%20Passages/'+encodeURIComponent(d.file);
    link.target='_blank';
    link.rel='noopener noreferrer';
    link.textContent=d.file.replace(/_Privacy_Passages\.pdf$/, '').replaceAll('_', ' ');
    const meta=document.createElement('small');
    meta.textContent=(d.level==='state' ? 'State level' : 'District level')+' · View privacy excerpt PDF ↗';
    card.append(link, meta);
    list.append(card);
  }
}
const originalShow=show;
show=function(code) { originalShow(code); renderSources(code); };
policyLevel.addEventListener('change', () => renderSources(s.value));
'''.replace('SOURCE_DATA',json.dumps(policy_docs))
        page=page.replace('<div id="detail"></div>', '<div id="detail"></div>'+source_ui)
        page=page.replace("s.value = 'GA';",source_script+"\ns.value = 'GA';")
    for a,b in [('PATHS',''.join(paths)),('LABELS',''.join(labels)),('DATA',data),('PALETTE',pal),('SMALL',json.dumps(small))]: page=page.replace(a,b)
    target.write_text(page)
if __name__=='__main__':
    with PdfPages(P/'us_privacy_specificity_report.pdf') as pdf:
        for k,title,maxv,suffix in metrics:
            f=draw(k,title,maxv); f.savefig(P/f'us_privacy_specificity_{suffix}.png',dpi=300); f.savefig(P/f'us_privacy_specificity_{suffix}.svg'); pdf.savefig(f); plt.close(f)
        for subset in [rows[:26],rows[26:]]:
            f,ax=plt.subplots(figsize=(11,8.5)); ax.axis('off'); ax.set_title('State-level data | reviewed privacy excerpts',fontsize=18,color=navy,pad=15); t=ax.table(cellText=[[r['state'],r['reviewed_n'],r['inventory_n'],fmt(val(r,'pct_categories_named'),'pct_categories_named'),fmt(val(r,'mean_named_categories'),'mean_named_categories'),fmt(val(r,'pct_docs_naming_any_pii'),'pct_docs_naming_any_pii')] for r in subset],colLabels=['State / DC','Reviewed','Inventory','Specificity','Mean count','Any PII'],loc='center',cellLoc='left'); t.auto_set_font_size(False);t.set_fontsize(9);t.scale(1,1.4);pdf.savefig(f);plt.close(f)
    interactive()
    if (P/'us_privacy_specificity_interactive (1).html').exists():
        interactive('us_privacy_specificity_interactive (1).html')
