#!/usr/bin/env python3
"""
Lumotive MD42 Smart Stitching — Hosted Dashboard
Reads pre-computed pipeline results from deploy_data/
"""

import os, json
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from dash import Dash, html, dcc, Input, Output, callback

# ═══════════════════════════════════════════════════════════════════
# LOAD PRE-COMPUTED DATA
# ═══════════════════════════════════════════════════════════════════

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'deploy_data')

BAGS = {}
for name in os.listdir(DATA_DIR):
    bag_dir = os.path.join(DATA_DIR, name)
    if not os.path.isdir(bag_dir): continue
    try:
        BAGS[name] = {
            'stats_3d': pd.read_json(f"{bag_dir}/stats_3d.json"),
            'stats_v2': pd.read_json(f"{bag_dir}/stats_v2.json"),
            'stats_v3': pd.read_json(f"{bag_dir}/stats_v3.json"),
            'sample_orig': json.load(open(f"{bag_dir}/sample_orig.json")),
            'sample_stitch': json.load(open(f"{bag_dir}/sample_stitch.json")),
            'sample_grids': json.load(open(f"{bag_dir}/sample_grids.json")),
        }
        print(f"  Loaded: {name} ({len(BAGS[name]['stats_3d'])} frames)")
    except Exception as e:
        print(f"  Error loading {name}: {e}")

bag_names = sorted(BAGS.keys())
print(f"\n{len(bag_names)} dataset(s) loaded: {bag_names}")


# ═══════════════════════════════════════════════════════════════════
# DASH APP
# ═══════════════════════════════════════════════════════════════════

app = Dash(__name__)
server = app.server  # needed for gunicorn
app.title = "Lumotive Smart Stitching Tool"

C = {
    'bg':'#0B0E14','surface':'#141820','card':'#1A1F2E','border':'#252B3B',
    'text':'#C8CDD8','dim':'#6B7280','white':'#F0F2F5',
    'cyan':'#22D3EE','green':'#34D399','red':'#F87171','amber':'#FBBF24',
    'purple':'#A78BFA','blue':'#60A5FA','pink':'#F472B6','teal':'#2DD4BF',
}
cs = {'backgroundColor':C['card'],'borderRadius':'12px','padding':'20px','border':f'1px solid {C["border"]}'}
PL = dict(template='plotly_dark', paper_bgcolor=C['card'], plot_bgcolor='rgba(0,0,0,0)',
          font=dict(family='-apple-system,sans-serif',size=11,color=C['text']),
          margin=dict(l=50,r=20,t=45,b=40))
mono = '"SF Mono","Fira Code",monospace'
label_s = {'color':C['dim'],'fontSize':'10px','letterSpacing':'1.5px','fontFamily':mono,
           'textTransform':'uppercase','marginBottom':'6px','display':'block'}

def efig(msg="No data"):
    f=go.Figure(); f.update_layout(**PL,height=300,annotations=[dict(text=msg,x=.5,y=.5,xref='paper',yref='paper',showarrow=False,font=dict(color=C['dim'],size=14))]); return f


# ═══════════════════════════════════════════════════════════════════
# LAYOUT
# ═══════════════════════════════════════════════════════════════════

app.layout = html.Div([

    # Header
    html.Div([
        html.Div([
            html.Div([
                html.Span("◆ ",style={'color':C['cyan'],'fontSize':'18px'}),
                html.Span("Smart Stitching Analytical Tool",style={'color':C['white'],'fontSize':'20px','fontFamily':mono,'fontWeight':'600'}),
            ]),
            html.P("Lumotive MD42 Stella-120 · Multi-Return LiDAR Fusion · Rain Artifact Detection",
                   style={'color':C['dim'],'fontSize':'11px','letterSpacing':'1px','margin':'2px 0 0 0'}),
        ]),
        html.Div([
            html.Span("ALY6980 CAPSTONE",style={'color':C['cyan'],'fontSize':'10px','letterSpacing':'2px',
                       'border':f'1px solid {C["cyan"]}33','padding':'4px 14px','borderRadius':'4px','fontFamily':mono}),
        ]),
    ], style={'display':'flex','justifyContent':'space-between','alignItems':'center',
              'padding':'16px 32px','backgroundColor':C['surface'],'borderBottom':f'1px solid {C["border"]}'}),

    # Dataset selector
    html.Div([
        html.Label("DATASET",style=label_s),
        dcc.Dropdown(id='bag-sel', options=[{'label':n,'value':n} for n in bag_names],
                     value=bag_names[0] if bag_names else None, style={'width':'260px','fontSize':'13px'}),
    ], style={'padding':'16px 32px','backgroundColor':C['surface'],'borderBottom':f'1px solid {C["border"]}'}),

    # Tabs
    dcc.Tabs(id='tabs', value='tab-eda', children=[
        dcc.Tab(label='EDA Overview',value='tab-eda',
                style={'backgroundColor':C['surface'],'color':C['dim'],'borderColor':C['border'],'fontFamily':mono,'fontSize':'12px','padding':'8px 20px'},
                selected_style={'backgroundColor':C['card'],'color':C['cyan'],'borderColor':C['cyan'],'fontFamily':mono,'fontSize':'12px','padding':'8px 20px'}),
        dcc.Tab(label='3D Pipeline',value='tab-3d',
                style={'backgroundColor':C['surface'],'color':C['dim'],'borderColor':C['border'],'fontFamily':mono,'fontSize':'12px','padding':'8px 20px'},
                selected_style={'backgroundColor':C['card'],'color':C['cyan'],'borderColor':C['cyan'],'fontFamily':mono,'fontSize':'12px','padding':'8px 20px'}),
        dcc.Tab(label='Image Fusion',value='tab-img',
                style={'backgroundColor':C['surface'],'color':C['dim'],'borderColor':C['border'],'fontFamily':mono,'fontSize':'12px','padding':'8px 20px'},
                selected_style={'backgroundColor':C['card'],'color':C['cyan'],'borderColor':C['cyan'],'fontFamily':mono,'fontSize':'12px','padding':'8px 20px'}),
        dcc.Tab(label='Comparison',value='tab-comp',
                style={'backgroundColor':C['surface'],'color':C['dim'],'borderColor':C['border'],'fontFamily':mono,'fontSize':'12px','padding':'8px 20px'},
                selected_style={'backgroundColor':C['card'],'color':C['cyan'],'borderColor':C['cyan'],'fontFamily':mono,'fontSize':'12px','padding':'8px 20px'}),
    ], style={'borderBottom':f'1px solid {C["border"]}'}),

    html.Div(id='tab-content', style={'maxWidth':'1400px','margin':'0 auto','padding':'20px 32px'}),

    # Footer
    html.Div([
        html.P("Team: Joseph, Sandra, Adlaw, Eric, Lin, Abigail · Lumotive Inc. × Northeastern University Vancouver · ALY6980 · May 2026",
               style={'color':C['dim'],'margin':'0','fontSize':'10px','fontFamily':mono,'textAlign':'center'}),
    ], style={'padding':'16px','borderTop':f'1px solid {C["border"]}'}),

], style={'backgroundColor':C['bg'],'minHeight':'100vh','fontFamily':'-apple-system,sans-serif'})


# ═══════════════════════════════════════════════════════════════════
# CALLBACKS
# ═══════════════════════════════════════════════════════════════════

@callback(Output('tab-content','children'), [Input('tabs','value'), Input('bag-sel','value')])
def render_tab(tab, name):
    if not name or name not in BAGS:
        return html.P("Select a dataset",style={'color':C['dim'],'textAlign':'center','padding':'40px'})
    b = BAGS[name]
    if tab == 'tab-eda': return render_eda(name, b)
    elif tab == 'tab-3d': return render_3d(name, b)
    elif tab == 'tab-img': return render_img(name, b)
    elif tab == 'tab-comp': return render_comp()
    return html.Div()


def kpi(label, val, sub, color=C['cyan']):
    return html.Div([
        html.P(label,style={**label_s,'textAlign':'center'}),
        html.H2(val,style={'color':color,'margin':'6px 0 2px','fontSize':'24px','fontWeight':'700','fontFamily':mono,'textAlign':'center'}),
        html.P(sub,style={'color':C['dim'],'margin':'0','fontSize':'10px','textAlign':'center'}),
    ], style={**cs,'padding':'16px'})


# ── EDA Tab ──
def render_eda(name, b):
    df = b['stats_3d']
    e1=df['echo1_total'].sum(); e2=df['echo2_total'].sum(); e3=df['echo3_total'].sum()
    rain_pct=100*df['stage1_rain_flagged'].sum()/e1 if e1>0 else 0

    kpis = html.Div([
        kpi("Echo 1 Points",f"{e1:,}","Primary return",C['red']),
        kpi("Echo 2 Points",f"{e2:,}","Recovery source",C['green']),
        kpi("Echo 3 Points",f"{e3:,}","Sparse fallback",C['blue']),
        kpi("Rain Artifacts",f"{rain_pct:.1f}%","Echo 1 < 5m",C['amber']),
        kpi("Frames",f"{len(df)}",name,C['purple']),
        kpi("Intensity","0.0","Not usable",C['dim']),
    ], style={'display':'grid','gridTemplateColumns':'repeat(auto-fit,minmax(160px,1fr))','gap':'12px','marginBottom':'20px'})

    findings = html.Div([
        html.H3("Key EDA Findings",style={'color':C['white'],'fontSize':'14px','fontFamily':mono,'marginBottom':'12px'}),
        html.Div([
            html.P("① Rain signature is stable: ~45% contamination across all frames. Fixed 5m threshold works.",style={'color':C['text'],'fontSize':'13px','marginBottom':'8px'}),
            html.P("② Echo 2 is the recovery source: median 21.7m range, ~627 pts/frame, 4.61% recovery ratio.",style={'color':C['text'],'fontSize':'13px','marginBottom':'8px'}),
            html.P("③ Intensity is not usable: median 0.0 across all echoes. Range-only approach required.",style={'color':C['text'],'fontSize':'13px','marginBottom':'8px'}),
            html.P("④ Echo 3 is negligible: sparse data, ~4 pts/frame average.",style={'color':C['text'],'fontSize':'13px','marginBottom':'8px'}),
            html.P("⑤ Spatial separation confirmed: rain cluster at origin, real objects at 20m+. No overlap.",style={'color':C['text'],'fontSize':'13px'}),
        ], style={'padding':'16px','backgroundColor':C['surface'],'borderRadius':'8px','border':f'1px solid {C["border"]}'}),
    ], style={**cs,'marginBottom':'20px'})

    fig_echo = go.Figure()
    fig_echo.add_trace(go.Scatter(x=df['frame_idx'],y=df['echo1_total'],name='Echo 1',line=dict(color=C['red'],width=2),fill='tozeroy',fillcolor='rgba(248,113,113,0.08)'))
    fig_echo.add_trace(go.Scatter(x=df['frame_idx'],y=df['echo2_total'],name='Echo 2',line=dict(color=C['green'],width=2)))
    fig_echo.add_trace(go.Scatter(x=df['frame_idx'],y=df['echo3_total'],name='Echo 3',line=dict(color=C['blue'],width=2)))
    fig_echo.update_layout(**PL,title='Points Per Echo Over Time',height=340,xaxis_title='Frame',yaxis_title='Points',legend=dict(orientation='h',y=-0.15))

    rain_pf=100*df['stage1_rain_flagged']/df['echo1_total']
    fig_rain=go.Figure()
    fig_rain.add_trace(go.Scatter(x=df['frame_idx'],y=rain_pf,mode='lines',line=dict(color=C['amber'],width=2),fill='tozeroy',fillcolor='rgba(251,191,36,0.1)'))
    fig_rain.add_hline(y=rain_pf.mean(),line_dash='dot',line_color=C['dim'],annotation_text=f"μ={rain_pf.mean():.1f}%")
    fig_rain.update_layout(**PL,title='Rain Contamination Per Frame',height=340,xaxis_title='Frame',yaxis_title='%')

    fig_pie=go.Figure(data=[go.Pie(labels=['Echo 1','Echo 2','Echo 3'],values=[e1,e2,e3],marker=dict(colors=[C['red'],C['green'],C['blue']]),textinfo='label+percent',hole=.45)])
    fig_pie.update_layout(**PL,title='Echo Volume',height=340,showlegend=False)

    return html.Div([kpis,findings,
        html.Div([html.Div([dcc.Graph(figure=fig_echo)],style={**cs,'flex':'1','minWidth':'400px'}),
                  html.Div([dcc.Graph(figure=fig_rain)],style={**cs,'flex':'1','minWidth':'400px'})],
                 style={'display':'flex','gap':'12px','marginBottom':'16px','flexWrap':'wrap'}),
        html.Div([dcc.Graph(figure=fig_pie)],style=cs),
    ])


# ── 3D Pipeline Tab ──
def render_3d(name, b):
    df=b['stats_3d']
    total_in=df['echo1_total'].sum()+df['echo2_total'].sum()+df['echo3_total'].sum()
    total_out=df['stitched_total'].sum(); removed=df['points_removed'].sum()

    kpis=html.Div([
        kpi("Input",f"{total_in:,}","All echoes"),kpi("Output",f"{total_out:,}","Stitched",C['green']),
        kpi("Removed",f"{removed:,}","Rain+noise",C['red']),kpi("Removal",f"{df['noise_removal_pct'].mean():.1f}%","Average",C['amber']),
        kpi("Latency",f"{df['total_ms'].mean():.1f}ms","Per frame",C['cyan']),
    ], style={'display':'grid','gridTemplateColumns':'repeat(auto-fit,minmax(150px,1fr))','gap':'10px','marginBottom':'16px'})

    fig_t=go.Figure()
    fig_t.add_trace(go.Scatter(x=df['frame_idx'],y=df['noise_removal_pct'],mode='lines',line=dict(color=C['red'],width=2),fill='tozeroy',fillcolor='rgba(248,113,113,0.1)'))
    fig_t.add_hline(y=df['noise_removal_pct'].mean(),line_dash='dot',line_color=C['dim'],annotation_text=f"μ={df['noise_removal_pct'].mean():.1f}%")
    fig_t.update_layout(**PL,title='Noise Removal Rate',height=300,xaxis_title='Frame',yaxis_title='%')

    fig_s=go.Figure()
    for col,nm,clr in [('stage2_confirmed_noise','Confirmed Noise',C['red']),('stage2_confirmed_valid','Recovered',C['green']),('stage1_passed','Clean',C['cyan'])]:
        fig_s.add_trace(go.Bar(x=df['frame_idx'],y=df[col],name=nm,marker_color=clr,opacity=.85))
    fig_s.update_layout(**PL,title='Stage Breakdown',height=300,barmode='stack',xaxis_title='Frame',yaxis_title='Points',legend=dict(orientation='h',y=-0.2))

    # 3D clouds
    frames=sorted(b['sample_orig'].keys())
    cloud_children = []
    for fi in frames[:3]:  # show first 3 sample frames
        orig=b['sample_orig'].get(fi,{})
        stitch_d=b['sample_stitch'].get(fi,{})
        sc=dict(xaxis_title='X',yaxis_title='Y',zaxis_title='Z',aspectmode='data',bgcolor='rgba(0,0,0,0)')
        cl={**PL,'height':420,'margin':dict(l=0,r=0,t=45,b=0),'scene':sc}

        if orig.get('points'):
            pts=np.array(orig['points']); r=np.array(orig['ranges'])
            fb=go.Figure(data=go.Scatter3d(x=pts[:,0],y=pts[:,1],z=pts[:,2],mode='markers',
                         marker=dict(size=1.5,color=r,colorscale='RdBu_r',opacity=.75,cmin=0,cmax=50,
                                     colorbar=dict(title='m',len=0.6,thickness=12))))
            fb.update_layout(**cl,title=f'BEFORE — Frame {fi} ({len(pts):,} pts)')
        else: fb=efig()

        if stitch_d.get('points'):
            pts=np.array(stitch_d['points']); src=np.array(stitch_d['source'])
            scm={'echo1_clean':C['cyan'],'echo1_recovered':C['green'],'density_kept':C['amber'],'echo2_recovery':C['purple'],'echo3_recovery':C['pink']}
            fa=go.Figure()
            for s,c in scm.items():
                m=src==s
                if m.sum()>0: fa.add_trace(go.Scatter3d(x=pts[m,0],y=pts[m,1],z=pts[m,2],mode='markers',marker=dict(size=1.5,color=c,opacity=.75),name=s.replace('_',' ').title()))
            fa.update_layout(**cl,title=f'AFTER — Frame {fi} ({len(pts):,} pts)',legend=dict(orientation='h',y=-.02,font=dict(size=9)))
        else: fa=efig()

        cloud_children.append(html.Div([
            html.Div([dcc.Graph(figure=fb)],style={'flex':'1'}),
            html.Div([dcc.Graph(figure=fa)],style={'flex':'1'}),
        ], style={'display':'flex','gap':'12px','marginBottom':'16px'}))

    # Latency + source
    fig_lat=go.Figure()
    for col,nm,clr in [('stage1_ms','Stage 1',C['red']),('stage2_ms','Stage 2',C['green']),('stage3_ms','Stage 3',C['blue'])]:
        fig_lat.add_trace(go.Bar(x=df['frame_idx'],y=df[col],name=nm,marker_color=clr,opacity=.85))
    fig_lat.update_layout(**PL,title='Processing Latency',height=300,barmode='stack',xaxis_title='Frame',yaxis_title='ms',legend=dict(orientation='h',y=-0.2))

    fig_src=go.Figure(data=[go.Pie(labels=['Echo 1 Clean','Recovered','Echo 2'],
                     values=[df['stage1_passed'].sum(),df['stage2_confirmed_valid'].sum(),df['echo2_total'].sum()],
                     marker=dict(colors=[C['cyan'],C['green'],C['purple']]),textinfo='label+percent',hole=.45)])
    fig_src.update_layout(**PL,title='Output Sources',height=300,showlegend=False)

    return html.Div([kpis,
        html.Div([html.Div([dcc.Graph(figure=fig_t)],style={**cs,'flex':'1','minWidth':'400px'}),
                  html.Div([dcc.Graph(figure=fig_s)],style={**cs,'flex':'1','minWidth':'400px'})],
                 style={'display':'flex','gap':'12px','marginBottom':'16px','flexWrap':'wrap'}),
        html.Div(cloud_children, style=cs),
        html.Div([html.Div([dcc.Graph(figure=fig_lat)],style={**cs,'flex':'1','minWidth':'400px'}),
                  html.Div([dcc.Graph(figure=fig_src)],style={**cs,'flex':'0.7','minWidth':'280px'})],
                 style={'display':'flex','gap':'12px','marginTop':'16px','flexWrap':'wrap'}),
    ])


# ── Image Fusion Tab ──
def render_img(name, b):
    try:
        df_v2=b['stats_v2']; df_v3=b['stats_v3']
        v2r = int(df_v2['replaced_e2'].sum() + df_v2['replaced_e3'].sum()) if 'replaced_e2' in df_v2.columns else 0
        v3r = int(df_v3['replaced_e2'].sum() + df_v3['replaced_e3'].sum()) if 'replaced_e2' in df_v3.columns else 0

        v2_susp = f"{int(df_v2['suspicious_total'].sum()):,}" if 'suspicious_total' in df_v2.columns else "N/A"
        v3_reg = f"{int(df_v3['num_regions'].sum()):,}" if 'num_regions' in df_v3.columns else "N/A"

        kpis=html.Div([
            kpi("V2 Suspicious", v2_susp, "Pixels flagged", C['amber']),
            kpi("V2 Replaced", f"{v2r:,}", "Echo 2+3", C['green']),
            kpi("V3 Regions", v3_reg, "Components", C['purple']),
            kpi("V3 Replaced", f"{v3r:,}", "Conservative", C['teal']),
        ], style={'display':'grid','gridTemplateColumns':'repeat(auto-fit,minmax(170px,1fr))','gap':'10px','marginBottom':'16px'})

        desc=html.Div([html.P("Version 2 uses hybrid region + pixel-selective fusion. Identifies suspicious pixels "
                              "in Echo 1 (near-range, dropout, local inconsistency), selectively replaces with Echo 2/3. "
                              "Recommended as the main prototype.",style={'color':C['text'],'fontSize':'12px','margin':'0'})],
                      style={'padding':'12px','backgroundColor':C['surface'],'borderRadius':'8px','border':f'1px solid {C["border"]}','marginBottom':'16px'})

        fig_v2=go.Figure()
        if 'replaced_e2' in df_v2.columns:
            fig_v2.add_trace(go.Bar(x=df_v2['frame_idx'],y=df_v2['replaced_e2'],name='Echo 2',marker_color=C['green']))
            fig_v2.add_trace(go.Bar(x=df_v2['frame_idx'],y=df_v2['replaced_e3'],name='Echo 3',marker_color=C['blue']))
        fig_v2.update_layout(**PL,title='V2: Replacements Per Frame',height=300,barmode='stack',xaxis_title='Frame',yaxis_title='Pixels',legend=dict(orientation='h',y=-0.2))

        # Sample grids
        grid_children = []
        for fi in sorted(b['sample_grids'].keys())[:3]:
            sg=b['sample_grids'][fi]
            def hm(g,t,cs_='Turbo'):
                f=go.Figure(data=go.Heatmap(z=np.flipud(np.array(g)),colorscale=cs_,showscale=True,colorbar=dict(thickness=10,len=0.8)))
                f.update_layout(template="plotly_dark",paper_bgcolor="#1A1F2E",plot_bgcolor="rgba(0,0,0,0)",font=dict(family="-apple-system,sans-serif",size=11,color="#C8CDD8"),title=dict(text=t,font=dict(size=12)),height=320,margin=dict(l=10,r=10,t=40,b=10),xaxis=dict(showticklabels=False,scaleanchor='y'),yaxis=dict(showticklabels=False)); return f
            def mhm(g,t):
                f=go.Figure(data=go.Heatmap(z=np.flipud(np.array(g,dtype=float)),colorscale=[[0,'#0B0E14'],[1,'#F0F2F5']],showscale=False))
                f.update_layout(template="plotly_dark",paper_bgcolor="#1A1F2E",plot_bgcolor="rgba(0,0,0,0)",font=dict(family="-apple-system,sans-serif",size=11,color="#C8CDD8"),title=dict(text=t,font=dict(size=12)),height=320,margin=dict(l=10,r=10,t=40,b=10),xaxis=dict(showticklabels=False,scaleanchor='y'),yaxis=dict(showticklabels=False)); return f
            def dhm(g,t):
                f=go.Figure(data=go.Heatmap(z=np.flipud(np.array(g,dtype=float)),colorscale=[[0,'#0B0E14'],[.33,'#3B82F6'],[.66,'#FBBF24'],[1,'#F472B6']],showscale=False))
                f.update_layout(template="plotly_dark",paper_bgcolor="#1A1F2E",plot_bgcolor="rgba(0,0,0,0)",font=dict(family="-apple-system,sans-serif",size=11,color="#C8CDD8"),title=dict(text=t,font=dict(size=12)),height=320,margin=dict(l=10,r=10,t=40,b=10),xaxis=dict(showticklabels=False,scaleanchor='y'),yaxis=dict(showticklabels=False)); return f

            grid_children.append(html.Div([
                html.H4(f"Frame {fi}",style={'color':C['white'],'fontFamily':mono,'fontSize':'14px','marginBottom':'8px'}),
                html.Div([html.Div([dcc.Graph(figure=hm(sg['e1'],'Echo 1'))],style={'flex':'1'}),
                          html.Div([dcc.Graph(figure=hm(sg['e2'],'Echo 2'))],style={'flex':'1'}),
                          html.Div([dcc.Graph(figure=hm(sg['e3'],'Echo 3'))],style={'flex':'1'})],
                         style={'display':'flex','gap':'8px','marginBottom':'8px'}),
                html.Div([html.Div([dcc.Graph(figure=mhm(sg['susp_v2'],'V2 Suspicious'))],style={'flex':'1'}),
                          html.Div([dcc.Graph(figure=dhm(sg['dec_v2'],'V2 Decision'))],style={'flex':'1'}),
                          html.Div([dcc.Graph(figure=hm(sg['fused_v2'],'V2 Fused'))],style={'flex':'1'})],
                         style={'display':'flex','gap':'8px','marginBottom':'8px'}),
                html.Div([html.Div([dcc.Graph(figure=mhm(sg['susp_v3'],'V3 Suspicious'))],style={'flex':'1'}),
                          html.Div([dcc.Graph(figure=dhm(sg['dec_v3'],'V3 Decision'))],style={'flex':'1'}),
                          html.Div([dcc.Graph(figure=hm(sg['fused_v3'],'V3 Fused'))],style={'flex':'1'})],
                         style={'display':'flex','gap':'8px'}),
            ], style={'marginBottom':'24px'}))

        return html.Div([kpis,desc,html.Div([dcc.Graph(figure=fig_v2)],style={**cs,'marginBottom':'16px'}),
                         html.Div(grid_children,style=cs)])
    except Exception as e:
        return html.Div([html.P(f"Error loading Image Fusion: {str(e)}",
                         style={'color':C['red'],'textAlign':'center','padding':'40px','fontFamily':mono})])


# ── Comparison Tab ──
def render_comp():
    if len(BAGS)<1: return html.P("No data",style={'color':C['dim']})

    comps=[]
    for n,b in BAGS.items():
        df=b['stats_3d']; dv2=b['stats_v2']; dv3=b['stats_v3']
        comps.append({'name':n,'frames':len(df),
            'total_in':int(df['echo1_total'].sum()+df['echo2_total'].sum()+df['echo3_total'].sum()),
            'total_out':int(df['stitched_total'].sum()),
            'removal':float(df['noise_removal_pct'].mean()),
            'latency':float(df['total_ms'].mean()),
            'v2r':int(dv2['replaced_e2'].sum()+dv2['replaced_e3'].sum()),
            'v3r':int(dv3['replaced_e2'].sum()+dv3['replaced_e3'].sum())})

    ths={'padding':'10px 16px','textAlign':'right','color':C['dim'],'fontSize':'10px','letterSpacing':'1px','fontFamily':mono,'borderBottom':f'1px solid {C["border"]}'}
    tds={'padding':'10px 16px','color':C['text'],'fontSize':'13px','fontFamily':mono,'borderBottom':f'1px solid {C["border"]}22'}

    rows=[html.Tr([html.Th("Dataset",style={**ths,'textAlign':'left'}),html.Th("Frames",style=ths),html.Th("Input",style=ths),html.Th("Output",style=ths),html.Th("Removal %",style=ths),html.Th("Latency",style=ths),html.Th("V2 Replaced",style=ths),html.Th("V3 Replaced",style=ths)])]
    for c in comps:
        rows.append(html.Tr([html.Td(c['name'],style={**tds,'textAlign':'left','fontWeight':'600'}),
            html.Td(f"{c['frames']}",style={**tds,'textAlign':'right'}),
            html.Td(f"{c['total_in']:,}",style={**tds,'textAlign':'right'}),
            html.Td(f"{c['total_out']:,}",style={**tds,'textAlign':'right'}),
            html.Td(f"{c['removal']:.1f}%",style={**tds,'textAlign':'right','color':C['red']}),
            html.Td(f"{c['latency']:.1f}ms",style={**tds,'textAlign':'right','color':C['cyan']}),
            html.Td(f"{c['v2r']:,}",style={**tds,'textAlign':'right','color':C['green']}),
            html.Td(f"{c['v3r']:,}",style={**tds,'textAlign':'right','color':C['teal']})]))

    chart=html.Div()
    if len(comps)>=2:
        names=[c['name'] for c in comps]
        fig=make_subplots(rows=1,cols=3,subplot_titles=['Noise Removal %','V2 Replacements','Latency (ms)'])
        fig.add_trace(go.Bar(x=names,y=[c['removal'] for c in comps],marker_color=[C['red'],C['amber']],showlegend=False),row=1,col=1)
        fig.add_trace(go.Bar(x=names,y=[c['v2r'] for c in comps],marker_color=[C['green'],C['teal']],showlegend=False),row=1,col=2)
        fig.add_trace(go.Bar(x=names,y=[c['latency'] for c in comps],marker_color=[C['cyan'],C['blue']],showlegend=False),row=1,col=3)
        fig.update_layout(**PL,height=320,title='Cross-Dataset Comparison')
        chart=html.Div([dcc.Graph(figure=fig)],style={**cs,'marginTop':'16px'})

    methods=html.Div([
        html.H3("Method Comparison",style={'color':C['white'],'fontSize':'14px','fontFamily':mono,'marginBottom':'12px'}),
        html.Div([
            html.Div([html.H4("3D Pipeline",style={'color':C['cyan'],'fontSize':'13px','fontFamily':mono,'marginBottom':'6px'}),
                      html.P("Range + Cross-Echo + Density on raw 3D points. ~44% removal, <10ms/frame.",style={'color':C['text'],'fontSize':'12px','margin':'0'})],
                     style={'padding':'14px','backgroundColor':C['surface'],'borderRadius':'8px','border':f'1px solid {C["border"]}','flex':'1'}),
            html.Div([html.H4("Version 2 (Recommended)",style={'color':C['green'],'fontSize':'13px','fontFamily':mono,'marginBottom':'6px'}),
                      html.P("Pixel-selective fusion on organized grid. Best balance of preservation and recovery.",style={'color':C['text'],'fontSize':'12px','margin':'0'})],
                     style={'padding':'14px','backgroundColor':C['surface'],'borderRadius':'8px','border':f'1px solid {C["green"]}33','flex':'1'}),
            html.Div([html.H4("Version 3 (Conservative)",style={'color':C['teal'],'fontSize':'13px','fontFamily':mono,'marginBottom':'6px'}),
                      html.P("Region-structured with morphological cleanup. Fewer replacements, higher confidence.",style={'color':C['text'],'fontSize':'12px','margin':'0'})],
                     style={'padding':'14px','backgroundColor':C['surface'],'borderRadius':'8px','border':f'1px solid {C["border"]}','flex':'1'}),
        ], style={'display':'flex','gap':'12px','flexWrap':'wrap'}),
    ], style={**cs,'marginTop':'16px'})

    conclusions=html.Div([
        html.H3("Key Conclusions",style={'color':C['white'],'fontSize':'14px','fontFamily':mono,'marginBottom':'12px'}),
        html.Div([
            html.P("• Pipeline generalizes across both capture conditions with consistent ~44% removal",style={'color':C['text'],'fontSize':'12px','marginBottom':'6px'}),
            html.P("• Echo 2 is the primary recovery source; Echo 3 contributes minimally",style={'color':C['text'],'fontSize':'12px','marginBottom':'6px'}),
            html.P("• Version 2 recommended for balancing preservation and recovery",style={'color':C['text'],'fontSize':'12px','marginBottom':'6px'}),
            html.P("• All methods real-time capable (<10ms/frame)",style={'color':C['text'],'fontSize':'12px','marginBottom':'6px'}),
            html.P("• Intensity data unusable; range-only approach necessary and sufficient",style={'color':C['text'],'fontSize':'12px'}),
        ], style={'padding':'16px','backgroundColor':C['surface'],'borderRadius':'8px','border':f'1px solid {C["border"]}'}),
    ], style={**cs,'marginTop':'16px'})

    return html.Div([html.Div([html.H3("Multi-Bag & Multi-Method Comparison",style={'color':C['white'],'fontSize':'14px','fontFamily':mono,'marginBottom':'16px'}),
                               html.Table(rows,style={'width':'100%','borderCollapse':'collapse'})],style=cs),
                     chart,methods,conclusions])


if __name__ == '__main__':
    app.run(debug=True, port=8050)
