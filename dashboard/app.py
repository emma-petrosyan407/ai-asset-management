from pathlib import Path
import sys
import ast
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from finance_core import evaluate
TABLES = ROOT / 'reports' / 'tables'
st.set_page_config(page_title='AI Asset Management', layout='wide')

def load(name):
    return pd.read_csv(TABLES / (name + '.csv'))

def money(x):
    return f'{x / 1e6:,.2f} M RUB'

SCENARIO_COLORS = {'Pessimistic': '#DC2626', 'Base': '#D97706', 'Optimistic': '#059669'}

def chart(fig):
    fig.update_layout(template='plotly_white', margin=dict(l=20, r=20, t=65, b=35), font=dict(size=13))
    st.plotly_chart(fig, width='stretch')

def table(df):
    st.dataframe(df, hide_index=True, width='stretch')

summary = load('financial_scenarios')
flows = load('financial_cash_flows')
monthly = load('monthly_kpis').sort_values('month')
outcomes = load('client_outcomes')
base = summary.set_index('scenario').loc['Base']
n = int(outcomes.clients.sum())
aum = float(outcomes.initial_aum.sum())
interactions = int(load('experiment_metrics').interactions.sum())
page = st.sidebar.radio('Navigation', ['Executive Overview','Client Analytics','Experiment Analysis','Financial Impact','Risk & Sensitivity','Investment Simulator','Methodology'])
st.title(page)
st.caption('AI Asset Management | Investment Feasibility & Risk Analytics')
st.info('Synthetic business data and illustrative financial assumptions. No actual AI deployment or realized business impact.')

if page == 'Executive Overview':
    a,b = st.columns(2)
    a.metric('Clients', f'{n:,}')
    b.metric('Closing AUM', f'{monthly.closing_aum.iloc[-1] / 1e9:,.2f} B RUB')
    c,d = st.columns(2)
    c.metric('Base NPV', money(base.npv_rub))
    d.metric('Base ROI', f'{base.roi_pct:.2f}%')
    st.warning('Recommendation: limited pilot, not full rollout under base assumptions.')
    chart(px.bar(summary, x='scenario', y='npv_rub', color='scenario',color_discrete_map=SCENARIO_COLORS, title='Three-year NPV (RUB)'))
    st.write('Measure active staff time, actual cash savings, retention and suitability before scaling.')
elif page == 'Client Analytics':
    chart(px.line(monthly,x='month',y='closing_aum',markers=True,title='Closing AUM (RUB)'))
    chart(px.bar(monthly,x='month',y='net_flow',title='Net client flows (RUB)'))
    seg=load('client_segments').groupby('segment',as_index=False)[['clients','final_aum','annual_fee_revenue','churned_clients']].sum()
    seg['churn_pct']=100*seg.churned_clients/seg.clients
    chart(px.bar(seg,x='segment',y='annual_fee_revenue',title='Annual fee revenue (RUB)'))
    chart(px.bar(seg,x='segment',y='churn_pct',title='Annual churn (%)'))
    table(seg)
elif page == 'Experiment Analysis':
    r=load('experiment_churn_results').iloc[0]
    a,b,c=st.columns(3)
    a.metric('AI churn',f'{r.ai_churn_pct:.2f}%')
    b.metric('Control churn',f'{r.control_churn_pct:.2f}%')
    c.metric('Difference',f'{r.effect_pp:.2f} pp')
    st.write(f'95% CI: [{r.ci_lower_pp:.2f}, {r.ci_upper_pp:.2f}] pp; p = {r.p_value:.4g}.')
    st.warning('Primary churn result is not statistically significant at 5%. Synthetic results are not empirical evidence.')
    op=load('experiment_client_operational')
    metric=st.selectbox('Operational metric',op.metric.tolist())
    row=op.set_index('metric').loc[metric]
    scale=1 if metric=='response_minutes' else 100
    unit='minutes' if scale==1 else 'percentage points'
    fig=go.Figure(go.Scatter(x=[row.difference*scale],y=[metric],mode='markers',error_x=dict(type='data',symmetric=False,array=[(row.ci_upper-row.difference)*scale],arrayminus=[(row.difference-row.ci_lower)*scale])))
    fig.add_vline(x=0,line_dash='dash'); fig.update_layout(title=f'AI minus Control, 95% CI ({unit})')
    chart(fig)
    st.caption(f'Exploratory reached-client comparison; Holm-adjusted p {'< 1e-300' if row.holm_p_value == 0 else format(row.holm_p_value, '.3g')}.')
    table(load('experiment_metrics')); table(op); table(load('experiment_sample_size')); table(load('market_event_analysis'))
elif page == 'Financial Impact':
    chart(px.bar(summary,x='scenario',y='npv_rub',color='scenario',color_discrete_map=SCENARIO_COLORS,title='NPV (RUB)'))
    initial=summary[['scenario','implementation_cost_rub']].copy(); initial['year']=0; initial['cumulative_cash_flow_rub']=-initial.implementation_cost_rub
    cf=pd.concat([initial[['scenario','year','cumulative_cash_flow_rub']],flows[['scenario','year','cumulative_cash_flow_rub']]]).sort_values('year')
    fig=px.line(cf,x='year',y='cumulative_cash_flow_rub',color='scenario',color_discrete_map=SCENARIO_COLORS,markers=True,title='Cumulative undiscounted cash flow (RUB)'); fig.add_hline(y=0); chart(fig)
    table(summary); table(flows)
    st.caption('ROI = net benefit / total cost. Payback is undiscounted; missing means not reached within horizon.')
elif page == 'Risk & Sensitivity':
    grid=load('financial_sensitivity').pivot(index='churn_reduction_pp',columns='active_minutes_saved',values='npv_rub')/1e6
    fig=go.Figure(go.Heatmap(z=grid.values,x=grid.columns,y=grid.index,colorscale='RdYlGn',zmid=0,colorbar=dict(title='M RUB'),text=np.round(grid.values,2),texttemplate='%{text}'))
    fig.update_layout(title='Base assumptions: NPV sensitivity',xaxis_title='Active minutes saved',yaxis_title='Churn reduction (pp)'); chart(fig)
    table(load('financial_break_even'))
    draws=load('uncertainty_draws'); neg=(draws.npv_rub<0).mean()
    st.metric('Negative NPV share (illustrative draws)',f'{neg:.2%}')
    fig=px.histogram(draws,x='npv_rub',nbins=50,title='Monte Carlo NPV (RUB)'); fig.add_vline(x=0,line_dash='dash'); chart(fig)
    drivers=load('uncertainty_drivers').rename(columns={'Unnamed: 0':'parameter'}).sort_values('spearman_rho')
    chart(px.bar(drivers,x='spearman_rho',y='parameter',orientation='h',title='Spearman rank correlations'))
    table(load('uncertainty_summary')); table(load('uncertainty_assumptions'))
    st.caption('10,000 draws per scenario; independent triangular inputs. Frequencies are conditional on assumptions; correlations are not causal.')
elif page == 'Investment Simulator':
    s=load('financial_assumptions').set_index('scenario').loc['Base'].to_dict(); s['scenario']='Custom'; s['adoption']=ast.literal_eval(s['adoption'])
    a,b=st.columns(2)
    with a:
        s['implementation_cost']=st.number_input('Implementation cost (RUB)',min_value=0,value=int(s['implementation_cost']),step=100000)
        s['annual_fixed_cost']=st.number_input('Annual fixed cost (RUB)',min_value=0,value=int(s['annual_fixed_cost']),step=100000)
        s['ai_cost_per_interaction']=st.number_input('AI cost per interaction (RUB)',min_value=0.0,value=float(s['ai_cost_per_interaction']))
        s['active_minutes_saved']=st.slider('Active minutes saved',0,60,int(s['active_minutes_saved']))
    with b:
        s['cash_realization']=st.slider('Cash realization (%)',0,100,int(s['cash_realization']*100))/100
        s['churn_reduction_pp']=st.slider('Churn reduction (pp)',-5.0,10.0,float(s['churn_reduction_pp']),0.1)
        rate=st.slider('Discount rate (%)',0,50,int(base.discount_rate_pct))/100
    cf,res=evaluate(s,n,aum,interactions,rate)
    a,b,c=st.columns(3); a.metric('NPV',money(res['npv_rub'])); b.metric('ROI',f"{res['roi_pct']:.2f}%" if np.isfinite(res['roi_pct']) else 'N/A'); c.metric('Payback',f"{res['payback_years']:.2f} years" if np.isfinite(res['payback_years']) else 'Not reached')
    chart(px.bar(cf,x='year',y='cash_flow_rub',title='Annual incremental cash flow (RUB)'))
    table(cf)
    st.download_button('Download scenario cash flows',cf.to_csv(index=False),'custom_cash_flows.csv','text/csv')
    st.caption('Fixed: adoption 50/75/90%; staff cost 1,200 RUB/hour; fee 1%; margin 70%; baseline churn 10.2%. Retained cohorts survive at baseline rate; pre-tax, no terminal value. Response latency is not active staff time.')
else:
    st.markdown('''### Methodology
- SQL aggregates synthetic client and interaction records.
- Primary endpoint: annual client churn, Fisher exact test and difference interval.
- Operational metrics: reached-client exploratory analysis with Holm adjustment.
- Financial model: incremental cash savings and retention contribution, surviving retained cohorts, three-year horizon, pre-tax, no terminal value.
- Monte Carlo: illustrative independent triangular assumptions, not calibrated forecasts.

### Limitations
Synthetic treatment effects are built into the generator. No production AI system, causal business validation or realized savings are demonstrated. A real pilot must measure staff effort, cash realization, suitability, privacy and compliance. The model uses a constant baseline and simplified retention dynamics.''')
