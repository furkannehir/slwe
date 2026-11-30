"""Plot input signals and direct observation counts only."""
import html
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .inputs import InputError,frequency,rolling_frequency,runs

COLORS=['#0072b2','#e69f00','#009e73','#cc79a7','#d55e00','#56b4e9','#7c3aed','#475569','#a16207','#0f766e']
BOUNDARIES={'activity_change':('#64748b','dash'),'same_activity_boundary':('#a78bfa','dot'),
            'artificial_concatenation':('#b45309','dashdot'),'eye_label_transition':('#7e22ce','dot'),'generating_regime_change':('#0369a1','dash')}


def extrema(y,budget=3000,forced=()):
    y=np.asarray(y);n=len(y)
    if n<=budget:return np.arange(n)
    keep={0,n-1};keep.update(int(t) for t in forced if 0<=t<n)
    valid=np.isfinite(y)
    for t in np.flatnonzero(np.r_[True,valid[1:]!=valid[:-1],True]):keep.update(v for v in (t-1,t,t+1) if 0<=v<n)
    edges=np.linspace(0,n,max(2,budget//4),dtype=int)
    for a,b in zip(edges[:-1],edges[1:]):
        if b<=a:continue
        keep.update((a,b-1));idx=np.flatnonzero(valid[a:b])+a
        if len(idx):keep.update((int(idx[np.argmin(y[idx])]),int(idx[np.argmax(y[idx])])) )
    return np.array(sorted(keep),int)


def config(name):
    return {'displaylogo':False,'doubleClick':'reset','scrollZoom':False,'responsive':True,
            'toImageButtonOptions':{'format':'png','filename':name,'scale':2}}


def style(fig,title,height=400):
    fig.update_layout(title={'text':title,'y':.999,'yanchor':'top','font':{'size':15}},height=height,template='plotly_white',
        margin={'l':65,'r':25,'t':100,'b':55},legend={'orientation':'h','y':1.02,'yanchor':'bottom','font':{'size':10}},
        font={'family':'Arial, sans-serif','size':11,'color':'#334155'},hovermode='closest',dragmode='zoom')
    return fig


def categorical_figure(r,start,end):
    fig=go.Figure();blocks=runs(r.observations,start,end)
    for c in range(r.k):
        xx=[];yy=[];data=[]
        for row in blocks[blocks.category==c].itertuples():
            xx.extend([row.visible_start-.5,row.visible_stop_exclusive-.5,None]);yy.extend([c,c,None])
            info=[int(row.run_start),int(row.run_stop_exclusive),int(row.full_run_length),int(row.category)]
            data.extend([info,info,info])
        fig.add_trace(go.Scatter(x=xx,y=yy,customdata=data,name=f'C{c}',mode='lines',connectgaps=False,
            line={'color':COLORS[c%len(COLORS)],'width':7},showlegend=r.k<=10,
            hovertemplate='Category C%{customdata[3]}<br>Original run [%{customdata[0]}, %{customdata[1]})<br>Full run length %{customdata[2]}<extra></extra>'))
    for segment in r.segments:
        if segment.stop<=start or segment.start>end:continue
        left=max(start-.5,segment.start-.5);right=min(end+.5,segment.stop-.5)
        fig.add_vrect(x0=left,x1=right,fillcolor='#93c5fd' if segment.id%2==0 else '#c4b5fd',opacity=.10,line_width=0,layer='below')
        if right-left>max(5,(end-start)/15):fig.add_annotation(x=(left+right)/2,y=r.k-.25,text=segment.label,showarrow=False,font={'size':10})
        if start<=segment.start<=end and segment.kind!='initial':
            color,dash=BOUNDARIES[segment.kind];fig.add_vline(x=segment.start,line_color=color,line_dash=dash,line_width=1)
    idx=np.arange(start,end+1)
    fig.add_trace(go.Scattergl(x=idx,y=r.observations[idx],customdata=r.labels[idx],mode='markers',showlegend=False,
        marker={'size':7,'opacity':.03,'color':'#334155'},name='Exact input samples',
        hovertemplate='Input index %{x}<br>Category C%{y}<br>Label %{customdata}<extra>Actual observation</extra>'))
    if r.dataset=='EEG Eye State':
        eye=np.array([1 if 'closed' in label else 0 for label in r.labels[start:end+1]])
        fig.add_trace(go.Scatter(x=np.arange(start,end+1),y=r.k+.2+.5*eye,customdata=eye,mode='lines',name='Eye label: 0=open / 1=closed',
            line={'color':'#7e22ce','shape':'hv'},hovertemplate='Input %{x}<br>Eye label %{customdata}<extra>Annotation only</extra>'))
    style(fig,r.run_id+' · exact categorical input order',450 if r.k>12 else 340)
    fig.update_xaxes(title='Input observation index · zero-based',range=[start-.5,end+.5])
    fig.update_yaxes(title='Category coordinate',tickvals=list(range(r.k)),ticktext=[f'C{c}' if not (r.dataset=='EEG Eye State' and c==7) else 'C7 / raw −1' for c in range(r.k)],
        range=[-.6,r.k+1 if r.dataset=='EEG Eye State' else r.k-.1],tickfont={'size':9 if r.k>12 else 11})
    return fig


def raw_figure(r,start,end,channels,time_axis=False,budget=3500):
    if r.raw is None:raise InputError('Numeric raw signals are unavailable.')
    if not channels:raise InputError('Select at least one raw channel.')
    if time_axis and (r.timestamps is None or r.raw_per_input!=1):raise InputError('No verified time alignment is available for these raw samples.')
    fig=make_subplots(rows=len(channels),cols=1,shared_xaxes=True,vertical_spacing=min(.10,.25/len(channels)),subplot_titles=list(channels))
    shown=total=0
    for row,channel in enumerate(channels,1):
        j=r.channels.index(channel)
        # CWRU files remain separate line segments, never a continuous waveform.
        pieces=r.segments if r.dataset=='CWRU' else [None]
        for piece_no,s in enumerate(pieces):
            a=max(start,s.start if s else start)*r.raw_per_input;b=min(end+1,s.stop if s else end+1)*r.raw_per_input
            if b<=a:continue
            indices=np.arange(a,b);values=r.raw[a:b,j];chosen=extrema(values,budget)
            x=r.timestamps[indices] if time_axis else indices
            inputs=indices[chosen]//r.raw_per_input;offsets=indices[chosen]%r.raw_per_input
            custom=np.column_stack([indices[chosen],inputs,r.source_recordings[inputs],r.source_sample_start[inputs]+offsets,r.labels[inputs]])
            fig.add_trace(go.Scattergl(x=x[chosen],y=values[chosen],customdata=custom,mode='lines',name=channel,
                legendgroup=channel,showlegend=piece_no==0,line={'color':COLORS[j%len(COLORS)],'width':1.3},connectgaps=False,
                hovertemplate=('Time %{x:.9f} seconds<br>' if time_axis else '')+'Raw global index %{customdata[0]}<br>Input index %{customdata[1]}<br>Source %{customdata[2]} / sample %{customdata[3]}<br>Annotation %{customdata[4]}<br>Value %{y:.10g}<extra>'+channel+'</extra>'),row=row,col=1)
            shown+=len(chosen);total+=len(values)
        for s in r.segments[1:]:
            if start<=s.start<=end:
                color,dash=BOUNDARIES.get(s.kind,('#64748b','dash'));where=r.timestamps[s.start] if time_axis else s.start*r.raw_per_input
                fig.add_vline(x=where,line_color=color,line_dash=dash,line_width=.8,row=row,col=1,exclude_empty_subplots=False)
        fig.update_yaxes(title='Original value',row=row,col=1)
    style(fig,r.run_id+' · original numeric inputs',max(370,210*len(channels)+150))
    fig.update_xaxes(title_text='Seconds · '+r.metadata['time_basis'] if time_axis else 'Raw sample index · '+('concatenated files; two raw samples per input' if r.raw_per_input==2 else 'one raw sample per input'),row=len(channels),col=1)
    return fig,{'display_points':shown,'raw_channel_samples':total,'display_sampled':shown<total}


def frequency_figure(obs,k,title,relative=False):
    f=frequency(obs,k);fig=go.Figure(go.Bar(x=[f'C{c}' for c in f.category],y=f['relative_frequency' if relative else 'count'],customdata=f[['count','relative_frequency']],
        marker_color=[COLORS[c%len(COLORS)] for c in f.category],hovertemplate='%{x}<br>Count %{customdata[0]}<br>Relative frequency %{customdata[1]:.6f}<extra></extra>'))
    style(fig,title,330);fig.update_yaxes(title='Relative category frequency' if relative else 'Observation count');fig.update_xaxes(title='Saved category coordinate');return fig


def rolling_figure(r,start,end,window,components):
    values,exposure=rolling_frequency(r.observations,r.k,window,start,end);idx=np.arange(start,end+1);fig=go.Figure()
    forced=[s.start-start for s in r.segments if start<=s.start<=end]
    for c in components:
        use=extrema(values[:,c],3000,forced)
        fig.add_trace(go.Scattergl(x=idx[use],y=values[use,c],customdata=exposure[use],mode='lines',name=f'C{c}',line={'color':COLORS[c%len(COLORS)]},
            hovertemplate='Input %{x}<br>Observed relative frequency %{y:.8f}<br>Trailing observations %{customdata}<extra>C'+str(c)+'</extra>'))
    style(fig,r.run_id+f' · trailing {window}-observation counts',380);fig.update_xaxes(title='Input observation index');fig.update_yaxes(title='Observed relative frequency',range=[-.02,1.02]);return fig


def runlength_figure(r,start,end):
    blocks=runs(r.observations,start,end);counts=blocks.visible_run_length.value_counts().sort_index();fig=go.Figure(go.Bar(x=counts.index,y=counts.values,marker_color='#2563eb'))
    style(fig,r.run_id+' · lengths of run intersections with selected range',330);fig.update_xaxes(title='Consecutive observations in selected range');fig.update_yaxes(title='Number of runs');return fig


def generating_figure(r,start,end):
    if r.generating is None:raise InputError('No saved generating probabilities for this real-world input.')
    fig=go.Figure();idx=np.arange(start,end+1)
    for c in range(r.k):fig.add_trace(go.Scatter(x=idx,y=r.generating[idx,c],mode='lines',name=f'C{c}',line={'color':COLORS[c%len(COLORS)],'shape':'hv'},hovertemplate='Input %{x}<br>Saved generating probability %{y:.8f}<extra>C'+str(c)+'</extra>'))
    style(fig,r.run_id+' · saved latent clean generating probabilities',350);fig.update_xaxes(title='Input observation index');fig.update_yaxes(title='Generating probability',range=[-.02,1.02]);return fig


def html_export(figures,r,start,end):
    text=html.escape(f'{r.dataset} · {r.run_id} · input indices [{start}, {end}] inclusive. '+r.metadata['alignment'])
    pieces=['<!doctype html><html><head><meta charset="utf-8"><title>Input data explorer</title></head><body style="font:15px Arial,sans-serif;margin:24px;color:#334155"><h1>Input data explorer</h1><p>'+text+'</p>']
    pieces.append('<p>Raw and categorical plots use their explicitly labeled native axes. Counts use every selected observation. Rolling counts include trailing history before the range and use partial windows at recording initialization. Display sampling never changes CSV values. Run distributions use intersections with the selected range; original run endpoints remain in the run table.</p>')
    pieces.append('<pre>'+html.escape(str(r.metadata))+'</pre><pre>'+html.escape('\n'.join(r.sources))+'</pre>')
    for i,fig in enumerate(figures):pieces.append(fig.to_html(full_html=False,include_plotlyjs=True if i==0 else False,include_mathjax=False,config=config(r.run_id+'_input_data')))
    return (''.join(pieces)+'</body></html>').encode('utf-8')
