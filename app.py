"""AUC University Path Finder — authentic map, honest routing, algorithm lab."""
from __future__ import annotations

import io
import json
from pathlib import Path

import fitz
import plotly.graph_objects as go
import requests
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

from algorithms.astar import dijkstra, search
from src.graph_loader import load_demo
from src.verified_graph import validate_verified

ROOT = Path(__file__).resolve().parent
PDF_URL = 'https://dir.aucegypt.edu/files/NCmap.pdf'
MAPS_URL = 'https://www.aucegypt.edu/maps'
INTERACTIVE_URL = 'https://cdn.maps.moderncampus.net/nucloudmap/index.html?map=40'
BUILDINGS_URL = 'https://www.aucegypt.edu/about/new-cairo-campus/buildings'

st.set_page_config(page_title='AUC Path Finder | AI Navigation', page_icon='🧭', layout='wide', initial_sidebar_state='expanded')
st.markdown('''<style>
:root {color-scheme:light}
[data-testid="stAppViewContainer"] {background:#f3f7fc;color:#152c46}
[data-testid="stSidebar"] {background:#ffffff;border-right:1px solid #dbe5ef}
.block-container {padding:1.25rem 2rem 2.5rem;max-width:1600px}
h1,h2,h3 {color:#132d4c;letter-spacing:-.03em}
.hero {background:linear-gradient(110deg,#122b4d 0%,#126477 100%);padding:23px 30px;border-radius:17px;color:white;margin-bottom:16px}
.hero h1 {color:#fff;font-size:2.1rem;margin:0 0 6px}
.hero p {color:#e1f5f7;margin:0;font-size:1rem}
.kicker {letter-spacing:.13em;color:#8be2d7;font-size:.7rem;font-weight:800;margin-bottom:9px}
.modebox {border:1px solid #c3d8ea;background:#eaf4fb;border-radius:12px;padding:12px 17px;color:#183d5b;margin:10px 0 16px;line-height:1.55}
.warnbox {border:1px solid #efcf8e;background:#fff8e8;border-radius:12px;padding:12px 17px;color:#78500d;margin:10px 0 16px;line-height:1.55}
.resultcard {background:white;border:1px solid #dce6f0;border-radius:12px;padding:14px 17px;min-height:102px}
.resultcard .tiny {color:#59748b;font-size:.74rem;font-weight:750;letter-spacing:.04em;text-transform:uppercase}
.resultcard .big {color:#143c5a;font-size:1.7rem;font-weight:800;margin-top:5px}
.resultcard .foot {font-size:.73rem;color:#58758b}
.stButton button {border-radius:9px}
[data-testid="stTabs"] button {font-weight:700}
</style>''', unsafe_allow_html=True)

@st.cache_data(show_spinner=False, ttl=3600)
def download_pdf():
    response = requests.get(PDF_URL, timeout=20, headers={'User-Agent': 'AUC-PathFinder-Coursework/1.0'})
    response.raise_for_status()
    raw = response.content
    if not raw.startswith(b'%PDF') or len(raw) > 18_000_000:
        raise ValueError('Map response is not a supported PDF')
    return raw

@st.cache_data(show_spinner=False)
def render_pdf(raw):
    doc = fitz.open(stream=raw, filetype='pdf')
    page = doc[0]
    pix = page.get_pixmap(matrix=fitz.Matrix(1.8, 1.8), alpha=False)
    image = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    doc.close()
    return image

def overlay_path(image, path, positions, start, goal):
    result = image.copy().convert('RGB')
    drawer = ImageDraw.Draw(result)
    coords = [(int(positions[n][0]*result.width), int(positions[n][1]*result.height)) for n in path]
    if len(coords) > 1:
        drawer.line(coords, fill='#057c6b', width=max(5, int(result.width*.006)), joint='curve')
    radius = max(10, int(result.width*.012))
    for i,(x,y) in enumerate(coords):
        color = '#1869ce' if i == 0 else '#dc5c35' if i == len(coords)-1 else '#087b71'
        drawer.ellipse((x-radius,y-radius,x+radius,y+radius),fill=color,outline='white',width=4)
    return result

@st.cache_data(show_spinner=False)
def source_data():
    return json.loads((ROOT/'data'/'auc_verified.json').read_text(encoding='utf-8'))

verified = source_data()
places = verified['locations']
labels = {p['id']: p['requested_name'] for p in places}
by_id = {p['id']:p for p in places}
demo, demo_graph = load_demo()
demo_positions = {n['id']:(n['x'],n['y']) for n in demo['nodes']}
demo_edges = [(e['a'],e['b']) for e in demo['edges']]

if 'blocked_edges' not in st.session_state: st.session_state.blocked_edges=[]
if 'start_node' not in st.session_state: st.session_state.start_node='N1'
if 'goal_node' not in st.session_state: st.session_state.goal_node='N3'
if 'auc_pdf' not in st.session_state: st.session_state.auc_pdf=None
if 'verified_payload' not in st.session_state: st.session_state.verified_payload=None

def restore():
    st.session_state.blocked_edges=[]

def reset():
    st.session_state.blocked_edges=[]
    st.session_state.start_node='N1'
    st.session_state.goal_node='N3'

st.markdown('''<div class="hero"><div class="kicker">AMERICAN UNIVERSITY IN CAIRO · NEW CAIRO CAMPUS</div>
<h1>University Path Finder</h1><p>Explore the actual AUC map · Demonstrate A* · Audit the evidence</p></div>''', unsafe_allow_html=True)

with st.sidebar:
    st.header('🧭 Route planner')
    st.caption('Academic demonstration; not official campus navigation.')
    loaded = None
    if st.session_state.verified_payload:
        try:
            loaded = validate_verified(st.session_state.verified_payload)
        except (ValueError, KeyError, TypeError) as exc:
            st.error(f'Imported graph invalid: {exc}')
    options = list(loaded[0]) if loaded else list(labels)
    if st.session_state.start_node not in options: st.session_state.start_node=options[0]
    if st.session_state.goal_node not in options: st.session_state.goal_node=options[0]
    st.selectbox('Start location', options, key='start_node', format_func=lambda n:loaded[2].get(n,n) if loaded else labels.get(n,n))
    st.selectbox('Destination', options, key='goal_node', format_func=lambda n:loaded[2].get(n,n) if loaded else labels.get(n,n))
    st.divider()
    st.markdown('**🚧 Blocked connections**')
    current_edges = [(e['a'],e['b']) for e in loaded[3]] if loaded else demo_edges
    edge_set = set(current_edges)
    st.session_state.blocked_edges=[e for e in st.session_state.blocked_edges if e in edge_set]
    st.multiselect('Select closed segments', current_edges, key='blocked_edges',
                   format_func=lambda e:f'{loaded[2].get(e[0],e[0]) if loaded else labels[e[0]]} ↔ {loaded[2].get(e[1],e[1]) if loaded else labels[e[1]]}')
    left,right=st.columns(2)
    left.button('Restore paths', on_click=restore, use_container_width=True)
    right.button('Reset', on_click=reset, use_container_width=True)
    st.divider()
    expanded_highlight=st.toggle('Highlight explored nodes', value=True)
    show_cost=st.toggle('Show edge costs', value=True)
    st.caption('In demo mode, h(n)=0 because graph coordinates and costs do not have a real-world scale.')

start,goal=st.session_state.start_node,st.session_state.goal_node
blocked=st.session_state.blocked_edges
is_real=loaded is not None
if is_real:
    graph, real_positions, real_names, real_edges=loaded
    # A verified dataset still uses h=0 by default. This is admissible even if a map image has no metric calibration.
    selected_names=real_names
else:
    graph=demo_graph
    selected_names=labels
result=search(graph,start,goal,blocked)
baseline=dijkstra(graph,start,goal,blocked)

if is_real:
    st.markdown('<div class="modebox"><b>REVIEWED DATA MODE</b> · Route calculated from your imported, reviewed pedestrian dataset. The app does not independently certify the dataset.</div>',unsafe_allow_html=True)
else:
    st.markdown('<div class="warnbox"><b>DEMO ROUTING MODE</b> · AUC names and the reference map are genuine, but route connections and costs are synthetic. <b>Do not use these routes for real-world walking directions.</b></div>',unsafe_allow_html=True)

r1,r2,r3,r4=st.columns(4)
def metric_box(column,title,value,foot):
    with column:
        st.markdown(f'<div class="resultcard"><div class="tiny">{title}</div><div class="big">{value}</div><div class="foot">{foot}</div></div>',unsafe_allow_html=True)
metric_box(r1,'Route cost',f'{result["cost"]:g}' if result['cost'] is not None else 'No route','meters (reviewed dataset)' if is_real else 'illustrative units, not meters')
metric_box(r2,'A* explored nodes',result['explored'],'expanded nodes')
metric_box(r3,'Dijkstra explored',baseline['explored'],'same graph and blocked paths')
metric_box(r4,'Closed segments',len(blocked),'currently excluded edges')
st.write('')
if result['cost'] is None:
    st.error('No available route for the selected start, destination and closures.')
else:
    st.success('Selected path: ' + ' → '.join(selected_names.get(n,n) for n in result['path']))

map_tab,algorithm_tab, evidence_tab = st.tabs(['🗺️ Campus map & route', '🧠 A* search explained', '📚 Sources & verification'])
with map_tab:
    map_col,guide_col=st.columns([3.2,1.15], gap='large')
    with guide_col:
        st.subheader('Actual AUC map')
        st.caption('Official map image is fetched directly from the university, not bundled or republished.')
        if st.button('Load AUC official map',type='primary',use_container_width=True):
            try:
                st.session_state.auc_pdf=download_pdf()
            except Exception as exc:
                st.error(f'Cannot load official map: {exc}')
        user_pdf=st.file_uploader('Or upload NCmap.pdf',type=['pdf'])
        if user_pdf is not None:
            st.session_state.auc_pdf=user_pdf.getvalue()
        st.link_button('Official maps page',MAPS_URL,use_container_width=True)
        st.link_button('Open interactive campus map',INTERACTIVE_URL,use_container_width=True)
        st.markdown('**Map location reference**')
        for node in [start,goal]:
            if not is_real and node in by_id:
                num=by_id[node].get('map_number')
                st.write(f'**{selected_names[node]}** — PDF marker {num if num is not None else "not listed"}')
        if not is_real:
            st.info('The A* demo route is shown in the graph below, NOT on the authentic map, because pedestrian edges have not been verified.')
        else:
            st.info('Reviewed-data route uses map points imported with the dataset; verify that they align with this particular PDF edition.')
    with map_col:
        if st.session_state.auc_pdf:
            try:
                map_image=render_pdf(st.session_state.auc_pdf)
                if is_real and result['path']:
                    map_image=overlay_path(map_image,result['path'],real_positions,start,goal)
                    st.image(map_image,caption='Official AUC PDF with reviewed dataset route overlay. Map alignment and review remain the dataset provider’s responsibility.',use_container_width=True)
                else:
                    st.image(map_image,caption='Official AUC campus illustration. The map is a geographic reference, not a surveyed walkway network.',use_container_width=True)
            except Exception as exc:
                st.error(f'PDF rendering failed: {exc}')
        else:
            st.info('Click **Load AUC official map** to display the actual campus map. An internet connection is needed the first time.')
            st.markdown(f'[View the original campus PDF]({PDF_URL})')
    if not is_real:
        st.markdown('#### Route simulation — separate from the authentic AUC map')
        st.caption('The graph below is synthetic. Use it to demonstrate A*, not to navigate AUC.')
        route_pairs={frozenset((a,b)) for a,b in zip(result['path'],result['path'][1:])}
        closed_pairs={frozenset(e) for e in blocked}
        fig=go.Figure()
        for edge in demo['edges']:
            a,b=edge['a'],edge['b']; p=frozenset((a,b)); x1,y1=demo_positions[a];x2,y2=demo_positions[b]
            closed=p in closed_pairs; active=p in route_pairs and not closed
            fig.add_trace(go.Scatter(x=[x1,x2],y=[y1,y2],mode='lines',line=dict(color='#d34a54' if closed else '#06816c' if active else '#a1aec1',width=7 if active else 3,dash='dash' if closed else 'solid'),hovertemplate=f'{labels[a]} ↔ {labels[b]}<br>Demo cost: {edge["weight"]}<extra></extra>',showlegend=False))
            if show_cost:
                fig.add_annotation(x=(x1+x2)/2,y=(y1+y2)/2,text=str(edge['weight']),showarrow=False,bgcolor='white',bordercolor='#d6e1eb',font=dict(size=12,color='#24435b'))
        for n in demo['nodes']:
            nid=n['id'];x,y=demo_positions[nid]
            color='#2877c8' if nid==start else '#cc6738' if nid==goal else '#e5a733' if expanded_highlight and nid in result['expanded'] else '#284866'
            fig.add_trace(go.Scatter(x=[x],y=[y],mode='markers+text',marker=dict(size=35,color=color,line=dict(width=2,color='white')),text=[nid],textposition='middle center',textfont=dict(color='white',size=12),hovertemplate=labels[nid]+'<extra></extra>',showlegend=False))
            fig.add_annotation(x=x,y=y+.45,text=labels[nid],showarrow=False,bgcolor='rgba(255,255,255,.95)',font=dict(size=11,color='#214056'))
        fig.update_layout(height=560,margin=dict(l=5,r=5,t=5,b=5),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='white',xaxis=dict(visible=False,range=[-.5,9.5],fixedrange=True),yaxis=dict(visible=False,range=[0,9.7],scaleanchor='x',scaleratio=1,fixedrange=True),dragmode=False)
        st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
        st.caption('🔵 Start · 🟠 Destination · 🟢 Chosen path · 🔴 Blocked · 🟡 Explored · Costs in arbitrary demo units')

with algorithm_tab:
    st.subheader('How A* makes a decision')
    st.latex(r'f(n)=g(n)+h(n)')
    st.write('**g(n)** = accumulated cost to n; **h(n)** = lower-bound estimate to goal; **f(n)** = priority used for expansion.')
    st.info('The default heuristic is h(n)=0, meaning A* has the same search ordering as Dijkstra in this dataset. This guarantees valid shortest-path costs but does not demonstrate heuristic-guided efficiency. A calibrated admissible distance heuristic can be enabled once physical coordinates are validated.')
    st.markdown('#### Expansion trace')
    st.dataframe([{'Step':t['step'],'Expanded node':selected_names.get(t['node'],t['node']),'g(n)':round(t['g'],2),'h(n)':round(t['h'],2),'f(n)':round(t['f'],2)} for t in result['trace']],use_container_width=True,hide_index=True)
    st.markdown('#### A* vs Dijkstra')
    cc1,cc2=st.columns(2)
    cc1.metric('A* expanded',result['explored'])
    cc2.metric('Dijkstra expanded',baseline['explored'])
    if result['cost']==baseline['cost']:
        st.success('Both algorithms agree on the shortest cost for this configuration.')
    else:
        st.error('Algorithms disagree; review the heuristic and graph data.')
    st.caption('“Explored” means each expansion/pop processed for the algorithm. Blocked edges are excluded before relaxation.')
    st.code('''f(n) = g(n) + h(n)\nwhile open_set:\n    current = pop_node_with_lowest_f()\n    if current == goal: return reconstruct_path()\n    for neighbor in available_neighbors(current):\n        if new_g < previous_g:\n            update_cost_and_parent()\n            push_with_priority(new_g + h(neighbor))''', language='python')

with evidence_tab:
    st.subheader('Verified names vs unverified pedestrian connectivity')
    st.caption('Building-name evidence does not imply evidence for walkways, entrances or measured travel distance.')
    records=[]
    for p in places:
        records.append({'ID':p['id'],'AUC location':p['requested_name'],'Historical PDF marker':p.get('map_number') or 'Not listed','Map label':p.get('map_label') or 'Not listed','Pedestrian paths':'Not verified'})
    st.dataframe(records,use_container_width=True,hide_index=True)
    st.markdown('**References:**')
    st.markdown(f'- [AUC official maps]({MAPS_URL})\n- [Historical campus illustration PDF]({PDF_URL})\n- [AUC current buildings and spaces]({BUILDINGS_URL})')
    st.markdown('#### Optional: import an audited pedestrian graph')
    st.write('Only a manually reviewed dataset with documentary evidence of each edge can enable route drawing on the official map. Sample format is included in `data/verified_graph_schema.example.json`. No verified pedestrian edges are bundled.')
    graph_upload=st.file_uploader('Load reviewed graph JSON',type='json')
    if graph_upload is not None:
        try:
            data_raw=graph_upload.getvalue()
            validate_verified(data_raw)
            if st.button('Activate reviewed dataset',type='primary'):
                st.session_state.verified_payload=data_raw.decode('utf-8')
                st.session_state.blocked_edges=[]
                st.rerun()
        except (ValueError,KeyError,TypeError,json.JSONDecodeError) as exc:
            st.error(f'Dataset rejected: {exc}')
    if is_real and st.button('Return to demo mode'):
        st.session_state.verified_payload=None
        st.session_state.blocked_edges=[]
        st.session_state.start_node='N1'
        st.session_state.goal_node='N3'
        st.rerun()
    st.warning('An imported dataset being structurally valid does not independently establish that its geographic statements are true. Verify with AUC facilities or a current surveyed map.')
st.caption('Unofficial academic project · Not affiliated with the American University in Cairo · Do not rely on demo routes for physical navigation')
