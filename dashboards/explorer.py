"""Data-only Streamlit pages. No research-result modules are imported."""
import numpy as np
import pandas as pd
import streamlit as st

from .inputs import DATASETS,InputError,InputRepository,frequency,observation_frame,raw_frame,rolling_frequency,runs
from .figures import categorical_figure,raw_figure,frequency_figure,rolling_figure,runlength_figure,generating_figure,html_export,config
from .ui import how_to_read


@st.cache_resource
def repository():return InputRepository()


def source_selector(repo,prefix):
    def choose(label,options,key,**kwargs):
        full=prefix+key
        if st.session_state.get(full) not in options:st.session_state[full]=options[0]
        return st.selectbox(label,options,key=full,**kwargs)
    dataset=choose('Dataset',list(DATASETS),'dataset');catalog=repo.catalog[repo.catalog.dataset==dataset]
    if dataset=='HASC':
        subject=choose('Subject',['All subjects',*sorted(catalog.subject.unique())],'subject')
        if subject!='All subjects':catalog=catalog[catalog.subject==subject]
    sequence=choose('Recording / scenario',catalog.sequence.drop_duplicates().tolist(),'recording')
    allowed=catalog[catalog.sequence==sequence];conditions=allowed.condition.drop_duplicates().tolist()
    condition=choose('Condition',conditions,'condition',format_func=lambda x:'Recorded (no added-noise variant saved)' if x=='recorded' else x)
    rid=allowed[allowed.condition==condition].run_id.iloc[0]
    return repo.load(rid)


def focus_segment():
    s=st.session_state;r=repository().load(s['_raw_rid']);segment=r.segment(s['raw_segment'])
    s['raw_start'],s['raw_end']=(segment.start,segment.stop-1) if segment else (0,r.n-1)


def ensure_range(changed):
    s=st.session_state
    if s['raw_start']>s['raw_end']:s['raw_end' if changed=='start' else 'raw_start']=s['raw_start' if changed=='start' else 'raw_end']


def window_controls(r,prefix='raw_'):
    identity=(r.dataset,r.sequence)
    if st.session_state.get(prefix+'identity')!=identity:
        st.session_state.update({prefix+'identity':identity,prefix+'segment':-1,prefix+'start':0,prefix+'end':r.n-1})
    options=[-1,*[s.id for s in r.segments]]
    if st.session_state.get(prefix+'segment') not in options:st.session_state[prefix+'segment']=-1
    st.selectbox('Activity / regime segment',options,key=prefix+'segment',format_func=lambda x:'Entire recording' if x==-1 else r.segment(x).name,
                 on_change=focus_segment if prefix=='raw_' else None)
    columns=st.columns(2)
    start=int(columns[0].number_input('Start input index (inclusive)',min_value=0,max_value=r.n-1,key=prefix+'start',on_change=ensure_range if prefix=='raw_' else None,args=('start',) if prefix=='raw_' else None))
    end=int(columns[1].number_input('End input index (inclusive)',min_value=0,max_value=r.n-1,key=prefix+'end',on_change=ensure_range if prefix=='raw_' else None,args=('end',) if prefix=='raw_' else None))
    return start,end


def show_chart(fig,name):
    st.plotly_chart(fig,width='stretch',theme=None,config=config(name))


def metadata_panel(r,start,end):
    for warning in r.warnings:st.warning(warning)
    fields={'Dataset':r.dataset,'Recording / scenario':r.run_id,'Subject':r.subject or 'Not applicable','Condition':r.condition,
            'Total categorical inputs':f'{r.n:,}','Alphabet size':str(r.k),'Inputs in selected range':f'{end-start+1:,}',
            'Available raw channels':', '.join(r.channels) if r.raw is not None else 'No numeric waveform available',
            'Raw samples per categorical input':str(r.raw_per_input),'Sample rate':r.metadata['sample_rate'],'Time basis':r.metadata['time_basis']}
    columns=st.columns(4)
    for column,title,value in zip(columns,('Input observations','Category alphabet','Available raw channels','Inputs in selected range'),(r.n,r.k,len(r.channels) if r.raw is not None else 0,end-start+1)):
        column.metric(title,f'{value:,}')
    st.caption(f'{r.subject or r.sequence} · {r.condition} · '+r.metadata['sample_rate'])
    st.caption(r.metadata['preprocessing']+' '+r.metadata['noise'])
    st.info(r.metadata['alignment'])
    with st.expander('Input metadata, source paths and preprocessing'):
        st.dataframe(pd.DataFrame(fields.items(),columns=['Metadata','Value']),hide_index=True,width='stretch')
        st.json(r.metadata);st.write(list(r.sources))


def render_sequence(r,start,end,window,components,representation,channels,time_axis=False,key='raw'):
    figures=[]
    if representation in ('Original raw observations','Both') and r.raw is not None:
        st.subheader('Original numeric signals')
        if channels:
            fig,info=raw_figure(r,start,end,channels,time_axis);figures.append(fig);show_chart(fig,f'{r.run_id}_raw_{start}-{end}')
            st.caption(f'{info["display_points"]:,} of {info["raw_channel_samples"]:,} channel samples rendered. '+('Display sampling preserves local extrema; select a short input range for every sample.' if info['display_sampled'] else 'Every selected raw channel sample is displayed.')+' '+r.metadata.get('raw_units',''))
            how_to_read('raw')
        else:st.info('Select a raw channel to display its original values.')
    if representation in ('Processed categorical observations','Both'):
        st.subheader('Categorical observations')
        fig=categorical_figure(r,start,end);figures.append(fig);show_chart(fig,f'{r.run_id}_categories_{start}-{end}')
        st.caption('Exact category order and run endpoints; hover the individual input samples. Annotation lines: gray dashed activity changes, purple dotted same-label/eye labels, brown dash-dot artificial concatenations, blue dashed generating regimes. Raw and categorical charts retain their own labeled axes; the sidebar range controls both. Browser zoom is independent when sample units differ.')
        how_to_read('categories')
    st.subheader('Observed category frequencies')
    fig=frequency_figure(r.observations[start:end+1],r.k,r.run_id+' · selected-range category counts');figures.append(fig);show_chart(fig,r.run_id+'_frequencies')
    how_to_read('frequency')
    with st.expander('Exact category counts and relative frequencies'):st.dataframe(frequency(r.observations[start:end+1],r.k),hide_index=True,width='stretch')
    st.subheader('Rolling observed distribution')
    if components:
        fig=rolling_figure(r,start,end,window,components);figures.append(fig);show_chart(fig,r.run_id+'_rolling')
    else:st.info('Select category components for the rolling-frequency plot.')
    st.caption(f'Trailing window: {window} categorical inputs, including prior history before the displayed range. At initialization, the denominator is min({window}, index+1). Windows do not restart at annotations. These are direct observation counts. All calculations and CSV values use every input; only long displayed lines are sampled.')
    how_to_read('rolling')
    from .probability import show_target
    fig=show_target(repository(),r,start,end,components,window)
    if fig is not None:figures.append(fig)
    st.subheader('Consecutive category repetitions')
    fig=runlength_figure(r,start,end);figures.append(fig);show_chart(fig,r.run_id+'_run_lengths')
    how_to_read('runs')
    with st.expander('Exact run boundaries and lengths'):
        st.dataframe(runs(r.observations,start,end),hide_index=True,width='stretch')
        st.caption('The histogram counts lengths of intersections with the selected range. The table retains original global run endpoints/full lengths and marks runs cut by the range; runs are not split at annotation boundaries.')
    if r.generating is not None:
        st.subheader('Known data-generation probabilities')
        fig=generating_figure(r,start,end);figures.append(fig);show_chart(fig,r.run_id+'_generation_metadata')
        st.caption(r.metadata['generating_probabilities'])
        how_to_read('generating')
    return figures


def region_comparison(r,sid):
    s=r.segment(sid)
    if s is None:return
    with st.expander('Compare two non-overlapping regions inside this segment'):
        st.caption(f'{s.label} · original interval [{s.start}, {s.stop}) · {s.length} inputs. This is a visual comparison of observations.')
        if s.length<2:st.info('At least two observations are required.');return
        middle=s.start+s.length//2;identity=(r.run_id,s.id)
        if st.session_state.get('_region_identity')!=identity:
            st.session_state.update(_region_identity=identity,region_a_start=s.start,region_a_end=middle-1,region_b_start=middle,region_b_end=s.stop-1)
        columns=st.columns(4)
        a=int(columns[0].number_input('Region A start',min_value=s.start,max_value=s.stop-1,key='region_a_start'))
        b=int(columns[1].number_input('Region A end (inclusive)',min_value=s.start,max_value=s.stop-1,key='region_a_end'))
        c=int(columns[2].number_input('Region B start',min_value=s.start,max_value=s.stop-1,key='region_b_start'))
        d=int(columns[3].number_input('Region B end (inclusive)',min_value=s.start,max_value=s.stop-1,key='region_b_end'))
        if a>b or c>d or not (b<c or d<a):st.warning('Choose valid, non-overlapping inclusive regions within this original segment.');return
        left,right=st.columns(2)
        for column,name,start,end in [(left,'A',a,b),(right,'B',c,d)]:
            with column:
                st.markdown(f'**Region {name} · [{start}, {end}] · {end-start+1} inputs**')
                show_chart(frequency_figure(r.observations[start:end+1],r.k,'Region '+name+' · observed relative frequencies',relative=True),r.run_id+'_region_'+name)
                show_chart(categorical_figure(r,start,end),r.run_id+'_region_'+name+'_categories')
                if r.raw is not None:
                    fig,_=raw_figure(r,start,end,list(r.channels[:2]));show_chart(fig,r.run_id+'_region_'+name+'_signals')
                st.dataframe(observation_frame(r,start,end,list(r.channels[:2])),hide_index=True,width='stretch',height=200)


def export_panel(r,start,end,window,figures,signature):
    with st.expander('Export selected input observations and figures'):
        st.caption('All CSVs use the inclusive sidebar input range at full resolution and include all available raw channels. Browser-only zoom does not change export exposure. Use each figure’s camera for its current PNG view. HTML includes the displayed figures and source metadata, with Plotly embedded for offline use.')
        if st.button('Prepare input data exports',key='prepare_raw_exports'):
            roll,denom=rolling_frequency(r.observations,r.k,window,start,end)
            frame=pd.DataFrame(roll,columns=[f'C{c}' for c in range(r.k)]);frame.insert(0,'input_index',np.arange(start,end+1));frame.insert(1,'window_observations',denom)
            frame.insert(0,'run_id',r.run_id);frame.insert(2,'window_requested',window)
            data={'observations':observation_frame(r,start,end).to_csv(index=False).encode(),'frequencies':frequency(r.observations[start:end+1],r.k).to_csv(index=False).encode(),
                  'runs':runs(r.observations,start,end).to_csv(index=False).encode(),'rolling':frame.to_csv(index=False).encode(),
                  'html':html_export(figures,r,start,end)}
            if r.raw is not None:data['raw_samples']=raw_frame(r,start,end).to_csv(index=False).encode()
            st.session_state['_raw_exports']=(signature,data)
        saved=st.session_state.get('_raw_exports')
        if saved and saved[0]==signature:
            name=f'{r.run_id}_inputs_{start}-{end}'
            for key,value in saved[1].items():st.download_button('Input figures · HTML' if key=='html' else key.replace('_',' ').title()+' · CSV',value,
                file_name=name+('_'+key+'.csv' if key!='html' else '.html'),mime='text/html' if key=='html' else 'text/csv',on_click='ignore',key='raw_download_'+key)


def explorer(repo):
    with st.sidebar:
        r=source_selector(repo,'raw_');st.session_state['_raw_rid']=r.run_id
        start,end=window_controls(r)
        options=['Both','Original raw observations','Processed categorical observations'] if r.raw is not None else ['Processed categorical observations']
        if st.session_state.get('raw_representation') not in options:st.session_state['raw_representation']=options[0]
        representation=st.selectbox('Data representation',options,key='raw_representation')
        if r.raw is None:st.caption('Numeric raw signals are unavailable for this selection. '+r.metadata['alignment'])
        channel_key='raw_channels'
        if st.session_state.get('_channel_source')!=r.dataset:
            st.session_state['_channel_source']=r.dataset;st.session_state[channel_key]=list(r.channels if r.dataset=='HASC' else r.channels[:2])
        st.session_state[channel_key]=[c for c in st.session_state.get(channel_key,[]) if c in r.channels]
        channels=st.multiselect('Raw channels',list(r.channels),key=channel_key,disabled=r.raw is None)
        time_axis=st.checkbox('Raw x-axis in seconds',key='raw_time_axis',value=False,disabled=r.timestamps is None or r.raw_per_input!=1)
        time_axis=time_axis and r.timestamps is not None and r.raw_per_input==1
        choice=st.selectbox('Rolling window',[20,50,100,200,'Custom'],index=2,key='raw_rolling_choice')
        window=int(st.number_input('Custom window observations',min_value=1,max_value=100000,value=50,key='raw_custom_window')) if choice=='Custom' else int(choice)
        if st.session_state.get('_component_source')!=(r.dataset,r.sequence):
            st.session_state['_component_source']=(r.dataset,r.sequence)
            st.session_state['raw_components']=list(range(r.k)) if r.k<=8 else list(np.argsort(-np.bincount(r.observations,minlength=r.k))[:6].astype(int))
        components=st.multiselect('Rolling category components',list(range(r.k)),key='raw_components',format_func=lambda c:f'C{c}')
        st.caption('For large alphabets the default components are the six most frequent in the entire recording. All categories remain available. All range indices refer to categorical inputs; CWRU shows two raw samples per input.')
    st.title(r.dataset+' · Data Explorer')
    st.caption('ACTUAL INPUTS · ORIGINAL SIGNALS · DIRECT OBSERVATION COUNTS')
    metadata_panel(r,start,end)
    figures=render_sequence(r,start,end,window,components,representation,channels,time_axis)
    st.subheader('Actual input observations')
    inspect_key='raw_inspect_index'
    if not start<=st.session_state.get(inspect_key,start)<=end:st.session_state[inspect_key]=start
    if inspect_key not in st.session_state:st.session_state[inspect_key]=start
    t=int(st.number_input('Inspect exact input index',min_value=start,max_value=end,key=inspect_key))
    st.dataframe(observation_frame(r,t,t),hide_index=True,width='stretch')
    with st.expander('Observation table for selected range'):
        st.dataframe(observation_frame(r,start,end,channels),hide_index=True,width='stretch',height=350)
    with st.expander('Original activity/regime annotation inventory'):
        st.dataframe(pd.DataFrame([{'segment':s.id,'start':s.start,'stop_exclusive':s.stop,'length':s.length,'label':s.label,'boundary_type':s.kind} for s in r.segments]),hide_index=True,width='stretch')
    region_comparison(r,st.session_state['raw_segment'])
    signature=(r.run_id,start,end,window,tuple(components),representation,tuple(channels),time_axis)
    export_panel(r,start,end,window,figures,signature)


def comparison(repo):
    st.title('Data Comparison')
    st.info('Each sequence keeps its own categories, raw axes and sampling metadata. Identical category numbers need not share a meaning. Observation indices are not interchangeable with seconds or with CWRU raw-sample indices.')
    selected=[];columns=st.columns(2)
    for side,column in zip(('A','B'),columns):
        with column:
            st.subheader('Sequence '+side);r=source_selector(repo,'compare_'+side+'_')
            identity=r.run_id;prefix='compare_'+side+'_'
            if st.session_state.get(prefix+'identity')!=identity:
                st.session_state.update({prefix+'identity':identity,prefix+'start':0,prefix+'end':min(r.n-1,999)})
                st.session_state[prefix+'components']=list(np.argsort(-np.bincount(r.observations[:1000],minlength=r.k))[:min(r.k,6)].astype(int))
            a=int(st.number_input('Start input index',min_value=0,max_value=r.n-1,key=prefix+'start'))
            b=int(st.number_input('End input index (inclusive)',min_value=0,max_value=r.n-1,key=prefix+'end'))
            if a>b:st.warning('Start must not exceed end.');selected.append(None);continue
            window=int(st.selectbox('Trailing observations',[20,50,100,200],index=2,key=prefix+'window'))
            channel_key=prefix+'channels'
            if channel_key not in st.session_state:st.session_state[channel_key]=list(r.channels[:1])
            elif any(c not in r.channels for c in st.session_state[channel_key]):st.session_state[channel_key]=list(r.channels[:1])
            chosen=st.multiselect('Numeric raw channels',list(r.channels),key=channel_key,disabled=r.raw is None)
            selected.append((r,a,b))
            st.caption(r.metadata['sample_rate']+' · '+r.metadata['noise'])
            for warning in r.warnings:st.warning(warning)
            show_chart(categorical_figure(r,a,b),r.run_id+'_comparison_categories_'+side)
            show_chart(frequency_figure(r.observations[a:b+1],r.k,r.run_id+' · independent relative frequencies',relative=True),r.run_id+'_comparison_counts_'+side)
            component_key=prefix+'components'
            if component_key not in st.session_state or any(c>=r.k for c in st.session_state[component_key]):
                st.session_state[component_key]=list(np.argsort(-np.bincount(r.observations[a:b+1],minlength=r.k))[:min(r.k,6)].astype(int))
            components=st.multiselect('Rolling category components',list(range(r.k)),key=component_key,format_func=lambda c:f'C{c}')
            show_chart(rolling_figure(r,a,b,window,components),r.run_id+'_comparison_rolling_'+side)
            show_chart(runlength_figure(r,a,b),r.run_id+'_comparison_runs_'+side)
            if r.raw is not None and chosen:
                fig,detail=raw_figure(r,a,b,chosen);show_chart(fig,r.run_id+'_comparison_raw_'+side)
                st.caption(f'Native raw sample-index axis; {detail["display_points"]:,}/{detail["raw_channel_samples"]:,} channel samples rendered. '+r.metadata['alignment'])
            else:st.caption('No compatible selected numeric raw channels for this sequence. '+r.metadata['alignment'])
            st.download_button('Sequence '+side+' observations · CSV',observation_frame(r,a,b).to_csv(index=False).encode(),file_name=r.run_id+f'_comparison_{a}-{b}.csv',mime='text/csv',on_click='ignore')
    if len(selected)==2 and all(s is not None for s in selected):
        left,right=selected;same=left[0].category_space==right[0].category_space and left[0].k==right[0].k
        if same:
            st.success('A shared category coordinate space is established by the saved preprocessing/generation metadata.')
            a=frequency(left[0].observations[left[1]:left[2]+1],left[0].k);b=frequency(right[0].observations[right[1]:right[2]+1],right[0].k)
            st.dataframe(pd.DataFrame({'category':a.category,'A_relative_frequency':a.relative_frequency,'B_relative_frequency':b.relative_frequency}),hide_index=True,width='stretch')
        else:st.warning('Different or unverified category spaces: the two category histograms must be interpreted independently; no coordinate-wise difference is calculated.')
