"""Illustrative conditional uncertainty, not calibrated forecasts."""
from pathlib import Path
import ast
import numpy as np
import pandas as pd
from finance_core import evaluate

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/tables'
RANGES = {
    'implementation_cost': (4e6, 6e6, 8e6),
    'annual_fixed_cost': (1.5e6, 2e6, 3e6),
    'active_minutes_saved': (5, 15, 25),
    'cash_realization': (.25, .60, .80),
    'ai_cost_per_interaction': (20, 30, 50),
    'churn_reduction_pp': (-1, 1, 2)
}

def simulate(base,n,aum,interactions,draws=10000,seed=2026,zero_retention=False):
    rng=np.random.default_rng(seed)
    x=pd.DataFrame({k:rng.triangular(*v,size=draws) for k,v in RANGES.items()})
    if zero_retention: x['churn_reduction_pp']=0.
    adoption=np.asarray(base['adoption'])
    # Vectorized equivalent of finance_core.evaluate, verified against scalar model.
    stock=np.zeros(draws); npv=-x.implementation_cost.to_numpy().copy()
    for year,a in enumerate(adoption,1):
        new=n*a*x.churn_reduction_pp.to_numpy()/100
        end=stock*(1-base.get('baseline_churn',.102))+new
        retention=(stock+end)/2*aum/n*base['fee_rate']*base['contribution_margin']
        labor=interactions*a*x.active_minutes_saved/60*base['hourly_staff_cost']*x.cash_realization
        cf=labor+retention-x.annual_fixed_cost-interactions*a*x.ai_cost_per_interaction
        npv+=cf.to_numpy()/1.18**year
        stock=end
    x['npv_rub']=npv
    for i in [0,draws//2,draws-1]:
        _,s=evaluate({**base,**x.iloc[i].drop('npv_rub').to_dict()},n,aum,interactions,.18)
        np.testing.assert_allclose(s['npv_rub'],npv[i],rtol=1e-10,atol=1e-6)
    return x

def main():
    base=pd.read_csv(OUT/'financial_assumptions.csv').query("scenario == 'Base'").iloc[0].to_dict()
    base['adoption']=ast.literal_eval(base['adoption'])
    clients=pd.read_csv(next((ROOT/'data').rglob('clients.csv')))
    interactions=pd.read_csv(next((ROOT/'data').rglob('interactions.csv')))
    args=(base,len(clients),clients.initial_aum_rub.sum(),len(interactions))
    rows=[]
    for label,zero in [('Illustrative independent inputs',False),('No retention benefit',True)]:
        x=simulate(*args,zero_retention=zero)
        y=x.npv_rub
        rows.append(dict(scenario=label,draws=len(y),mean_npv_rub=y.mean(),p05=y.quantile(.05),median=y.median(),p95=y.quantile(.95),negative_npv_share=(y<0).mean()))
        if not zero:
            x.to_csv(OUT/'uncertainty_draws.csv',index=False)
            x.corr(method='spearman').npv_rub.drop('npv_rub').rename('spearman_rho').to_csv(OUT/'uncertainty_drivers.csv')
    pd.DataFrame(rows).to_csv(OUT/'uncertainty_summary.csv',index=False)
    pd.DataFrame(RANGES,index=['low','mode','high']).T.to_csv(OUT/'uncertainty_assumptions.csv')
    print(pd.DataFrame(rows).to_string(index=False))
    print('UNCERTAINTY VALIDATION: SUCCESS')
if __name__=='__main__': main()
