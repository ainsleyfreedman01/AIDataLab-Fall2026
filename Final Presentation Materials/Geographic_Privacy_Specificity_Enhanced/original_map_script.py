#!/usr/bin/env python3
"""State-level K–12 AI privacy-specificity map.

Usage (in the AIDataLab-Fall2026 repository):
    python -m pip install matplotlib bokeh
    python Geographic-Policy-Analysis/make_state_privacy_map.py

The script uses ../PII and AI Tools/pii_and_tools_by_document.csv if found,
otherwise the checked-in state_aggregates_source.csv snapshot.
"""
from __future__ import annotations
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.patches import Polygon
from matplotlib.cm import ScalarMappable
from bokeh.plotting import figure, output_file, save
from bokeh.models import ColumnDataSource, HoverTool, ColorBar, LinearColorMapper, BasicTicker, Label
from bokeh.layouts import column, row
from bokeh.models import Div
from bokeh.resources import INLINE

HERE = Path(__file__).resolve().parent
SOURCE_DEFAULT = HERE.parent / 'PII and AI Tools' / 'pii_and_tools_by_document.csv'
STATE_CODES = dict(zip(
    'Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|District of Columbia|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming'.split('|'),
    'AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()
))
C_BG='#f8fafc'; C_TEXT='#132b40'; C_SOFT='#5d7281'; C_MISSING='#dce4e9'
PALETTE=['#d5e9ec','#bfdee1','#76b6b9','#36858e','#125460','#15374d']
CMAP=mcolors.LinearSegmentedColormap.from_list('privacy_specificity', PALETTE)


def aggregate_raw(path: Path):
    agg=defaultdict(lambda:dict(n_all=0,n_excerpt=0,n_district_excerpt=0,sum_all=0,sum_excerpt=0,sum_district_excerpt=0,positive=0))
    with path.open('r', encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            state=r['state'].strip();a=agg[state]; count=int(float(r['pii_item_count'] or 0)); no_pdf=r['pii_definition_level'].startswith('no PDF')
            a['n_all']+=1;a['sum_all']+=count
            if not no_pdf:
                a['n_excerpt']+=1;a['sum_excerpt']+=count
                if count>0:a['positive']+=1
                if r['level'].strip().lower()=='district':
                    a['n_district_excerpt']+=1;a['sum_district_excerpt']+=count
    return agg


def aggregate_snapshot(path: Path):
    out={}
    with path.open('r', encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            state=r.pop('state'); out[state]={k:int(v) for k,v in r.items()}
    return out


def make_summary(aggs):
    summary=[]
    for state in STATE_CODES:
        a=aggs.get(state,dict(n_all=0,n_excerpt=0,n_district_excerpt=0,sum_all=0,sum_excerpt=0,sum_district_excerpt=0,positive=0))
        n=a['n_excerpt']; dn=a['n_district_excerpt']
        summary.append(dict(state=state, state_code=STATE_CODES[state], policy_documents=a['n_all'],analyzed_documents=n,
            no_excerpt_documents=a['n_all']-n, avg_pii_categories=round(a['sum_excerpt']/n,4) if n else None,
            documents_with_named_pii=a['positive'], pct_documents_with_named_pii=round(100*a['positive']/n,2) if n else None,
            district_analyzed_documents=dn, district_avg_pii_categories=round(a['sum_district_excerpt']/dn,4) if dn else None))
    return summary


def write_summary(rows,path):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)


def render_png(rows, shapes, path):
    d={r['state_code']:r for r in rows}; vmax=max(r['avg_pii_categories'] or 0 for r in rows)
    fig=plt.figure(figsize=(15.4,9.1), facecolor=C_BG)
    fig.text(.045,.937,'Where do K–12 AI policies define student data most explicitly?',fontsize=21.5,weight='bold',color=C_TEXT)
    fig.text(.045,.896,'Average number of PII categories named per reviewed policy excerpt, by state',fontsize=13.2,color=C_SOFT)
    ax=fig.add_axes([.035,.143,.714,.735]);ax.set_xlim(0,86);ax.set_ylim(0,82);ax.set_aspect('equal');ax.set_axis_off()
    for ab, components in shapes.items():
        r=d.get(ab);v=r['avg_pii_categories'] if r else None
        color=CMAP(v/vmax) if v is not None else C_MISSING
        for xs,ys in components:
            if len(xs)<3:continue
            ax.add_patch(Polygon(list(zip(xs,ys)),closed=True,edgecolor='#f9fcfd' if ab!='HI' else '#6f8794',linewidth=.67 if ab!='HI' else .9,facecolor=color,zorder=2))
    # thin emphasis around geographic insets
    ax.text(9,2.25,'ALASKA',fontsize=9.6,color=C_TEXT,weight='bold',zorder=5)
    ax.text(38,5.8,'HAWAII',fontsize=9.6,color=C_TEXT,weight='bold',zorder=5)
    # Map explanatory legend
    cbax=fig.add_axes([.103,.111,.49,.021]);norm=mcolors.Normalize(vmin=0,vmax=vmax)
    cb=fig.colorbar(ScalarMappable(norm=norm,cmap=CMAP), cax=cbax, orientation='horizontal')
    cb.set_ticks([0,2,4,6,8,9]);cb.ax.tick_params(labelsize=9.5,length=0,pad=5,colors=C_TEXT);cb.outline.set_visible(False)
    fig.text(.102,.144,'Fewer named PII categories',color=C_SOFT,fontsize=10)
    fig.text(.593,.144,'More named categories',color=C_SOFT,fontsize=10,ha='right')
    fig.patches.append(plt.Rectangle((.621,.110),.014,.022,facecolor=C_MISSING,edgecolor='none',transform=fig.transFigure))
    fig.text(.640,.110,'No usable excerpt',fontsize=9.6,color=C_SOFT,va='bottom')
    # Right panel
    x=.772
    fig.text(x,.817,'DATA COVERAGE',fontsize=10,color=C_SOFT,weight='bold')
    num_documents=sum(r['policy_documents'] for r in rows)
    n_reviewed=sum(r['analyzed_documents'] for r in rows)
    n_areas=sum(r['analyzed_documents']>0 for r in rows)
    fig.text(x,.758,str(n_reviewed),fontsize=28,weight='bold',color=C_TEXT)
    fig.text(x+.077,.765,'reviewed excerpts',fontsize=11.5,color=C_SOFT)
    fig.text(x,.702,str(n_areas),fontsize=23,weight='bold',color=C_TEXT)
    fig.text(x+.056,.709,'states / DC with data',fontsize=11,color=C_SOFT)
    fig.text(x,.664,f'{num_documents-n_reviewed} / {num_documents} inventoried docs have no usable excerpt',fontsize=9.2,color=C_SOFT)
    fig.lines.append(plt.Line2D([x,.964],[.627,.627],transform=fig.transFigure,color='#d5e0e7',lw=1))
    fig.text(x,.599,'HIGHEST SAMPLE AVERAGES',fontsize=10,color=C_SOFT,weight='bold')
    top=sorted((r for r in rows if r['avg_pii_categories'] is not None),key=lambda r:-r['avg_pii_categories'])[:5]
    for i,r in enumerate(top):
        y=.550-i*.054
        fig.text(x,y,r['state'],fontsize=11.2,color=C_TEXT)
        fig.text(.948,y,f"{r['avg_pii_categories']:.2f}",fontsize=12.5,weight='bold',ha='right',color=C_TEXT)
        fig.text(x,y-.020,f"n = {r['analyzed_documents']} document{'s' if r['analyzed_documents']!=1 else ''}",fontsize=9.1,color=C_SOFT)
    fig.lines.append(plt.Line2D([x,.964],[.256,.256],transform=fig.transFigure,color='#d5e0e7',lw=1))
    fig.text(x,.226,'HOW TO READ THIS MAP',fontsize=10,color=C_SOFT,weight='bold')
    fig.text(x,.192,'Darker = more categories named',fontsize=10,color=C_TEXT)
    fig.text(x,.169,'Not a measure of legal strength',fontsize=10,color=C_TEXT)
    fig.text(x,.145,'State sample sizes vary substantially',fontsize=10,color=C_TEXT)
    fig.text(.045,.053,'Source: AIDataLab-Fall2026 / PII and AI Tools / pii_and_tools_by_document.csv',fontsize=9.9,color=C_SOFT)
    fig.text(.045,.031,'Metric excludes 21 documents with no privacy-excerpt PDF. Zero = no PII category found in a reviewed excerpt; gray = no usable excerpt.',fontsize=9.2,color=C_SOFT)
    fig.savefig(path,dpi=160,facecolor=fig.get_facecolor(),bbox_inches='tight',pad_inches=.28)
    plt.close(fig)


def render_html(rows, shapes, path):
    d={r['state_code']:r for r in rows};vmax=max(r['avg_pii_categories'] or 0 for r in rows)
    palette=[mcolors.to_hex(CMAP(i/255)) for i in range(256)]
    mapper=LinearColorMapper(palette=palette,low=0,high=vmax,nan_color=C_MISSING)
    data={k:[] for k in ['xs','ys','state','code','average','n','n_all','missing','positive','color']}
    for ab,components in shapes.items():
        r=d.get(ab);v=r['avg_pii_categories'] if r else None
        col=mcolors.to_hex(CMAP(v/vmax)) if v is not None else C_MISSING
        for xs,ys in components:
            if len(xs)<3:continue
            for k,val in {'xs':xs,'ys':ys,'state':r['state'] if r else ab,'code':ab,
                'average':f'{v:.2f}' if v is not None else 'No usable excerpt',
                'n':r['analyzed_documents'] if r else 0,'n_all':r['policy_documents'] if r else 0,
                'missing':r['no_excerpt_documents'] if r else 0,
                'positive':r['documents_with_named_pii'] if r else 0,'color':col}.items():data[k].append(val)
    src=ColumnDataSource(data)
    p=figure(width=1010,height=730,x_range=(0,86),y_range=(0,82),match_aspect=True,
        tools='pan,wheel_zoom,box_zoom,reset,save',active_scroll='wheel_zoom',toolbar_location='right',
        background_fill_color=C_BG,border_fill_color=C_BG,outline_line_color=None)
    glyph=p.patches('xs','ys',source=src,fill_color='color',fill_alpha=1,line_color='#819aa5',line_width=.7)
    hover=HoverTool(renderers=[glyph],tooltips=[('State','@state'),('Average named PII categories','@average'),('Reviewed excerpts','@n'),('Documents in inventory','@n_all'),('No excerpt available','@missing'),('Reviewed docs naming PII','@positive')]);p.add_tools(hover)
    p.grid.visible=False;p.axis.visible=False
    p.add_layout(Label(x=9,y=1,text='ALASKA',text_font_size='10pt',text_font_style='bold',text_color=C_TEXT))
    p.add_layout(Label(x=38,y=5,text='HAWAII',text_font_size='10pt',text_font_style='bold',text_color=C_TEXT))
    p.add_layout(ColorBar(color_mapper=mapper,location=(0,0),orientation='horizontal',width=570,height=14,
        title='Average named PII categories per reviewed document',title_text_font_size='10pt',
        major_label_text_font_size='9pt',major_tick_line_color=None,bar_line_color=None,background_fill_color=C_BG), 'below')
    title=Div(text=f'''<div style="font-family:system-ui,Arial;padding:15px 4px 2px 4px;color:{C_TEXT}">
      <h1 style="font-size:25px;margin:0 0 8px 0">Geographic distribution of K–12 AI privacy specificity</h1>
      <div style="font-size:14px;color:{C_SOFT}">Average number of explicitly named personal-data categories across reviewed excerpts. Hover over a state to explore sample size.</div></div>''',width=1250)
    ranked=sorted([r for r in rows if r['avg_pii_categories'] is not None],key=lambda r:-r['avg_pii_categories'])[:7]
    n=sum(r['analyzed_documents'] for r in rows)
    sidebar=f'''<div style="font-family:system-ui,Arial;width:265px;padding:28px 7px 0 8px;color:{C_TEXT};font-size:13px">
      <div style="font-size:12px;color:{C_SOFT};letter-spacing:1px;font-weight:bold">SAMPLE COVERAGE</div>
      <div style="font-size:30px;font-weight:700;margin-top:8px">{n}<span style="font-size:13px;font-weight:400;margin-left:8px">reviewed documents</span></div>
      <div style="font-size:30px;font-weight:700;margin-top:6px">{sum(r['analyzed_documents']>0 for r in rows)}<span style="font-size:13px;font-weight:400;margin-left:8px">states / DC represented</span></div>
      <div style="color:{C_SOFT};padding-top:10px;font-size:12px">Gray = no usable privacy excerpt (Kansas and Nebraska)</div>
      <hr style="border:0;border-top:1px solid #d7e1e6;margin:26px 0">
      <div style="font-size:12px;color:{C_SOFT};letter-spacing:1px;font-weight:bold;margin-bottom:13px">TOP SAMPLE AVERAGES</div>
      {''.join('<div style="display:flex;justify-content:space-between;margin:0 0 12px 0"><div>'+r['state']+'<div style="font-size:11px;color:'+C_SOFT+'">n='+str(r['analyzed_documents'])+'</div></div><b>'+f'{r["avg_pii_categories"]:.2f}'+'</b></div>' for r in ranked)}
      <hr style="border:0;border-top:1px solid #d7e1e6;margin:24px 0">
      <div style="font-size:12px;line-height:1.6;color:{C_SOFT}">Dark colors mean more types of PII are named, <b>not</b> stronger privacy protection. Excerpt-based counts and unequal state sample sizes limit generalizability.</div>
      </div>'''
    layout=column(title,row(p,Div(text=sidebar,width=295),spacing=16),Div(text=f'<div style="font:12px system-ui;color:{C_SOFT};padding:2px 4px 16px 4px">Source: AIDataLab-Fall2026 / PII and AI Tools / pii_and_tools_by_document.csv. Based on {n} documents with a usable privacy excerpt. Zoom/pan to inspect small states.</div>',width=1290))
    output_file(path,title='K–12 AI Policy Privacy Specificity | State Map',mode='inline')
    save(layout,resources=INLINE,title='K–12 AI Policy Privacy Specificity')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path,default=SOURCE_DEFAULT,help='Raw repository CSV; falls back to included aggregated snapshot')
    parser.add_argument('--outdir',type=Path,default=HERE);args=parser.parse_args();args.outdir.mkdir(parents=True,exist_ok=True)
    aggs=aggregate_raw(args.source) if args.source.exists() else aggregate_snapshot(HERE/'state_aggregates_source.csv')
    rows=make_summary(aggs)
    shapes=json.loads((HERE/'state_shapes.json').read_text())
    assert len(rows)==51 and len(shapes)==51
    write_summary(rows,args.outdir/'state_privacy_summary.csv')
    render_png(rows,shapes,args.outdir/'privacy_specificity_us_map.png')
    render_html(rows,shapes,args.outdir/'privacy_specificity_us_interactive.html')
    print(f'Used: {args.source if args.source.exists() else HERE/"state_aggregates_source.csv"}')
    print('Docs:',sum(r['policy_documents'] for r in rows),'analyzed:',sum(r['analyzed_documents'] for r in rows))
    for name in ['privacy_specificity_us_map.png','privacy_specificity_us_interactive.html','state_privacy_summary.csv']:
        file=args.outdir/name; print(name,file.stat().st_size,'bytes')

if __name__=='__main__':main()
