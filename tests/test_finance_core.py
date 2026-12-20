import unittest
import numpy as np
from src.finance_core import evaluate

class FinanceTests(unittest.TestCase):
    def setUp(self):
        self.s=dict(scenario='test', implementation_cost=100, annual_fixed_cost=10, ai_cost_per_interaction=2, active_minutes_saved=30, hourly_staff_cost=60, cash_realization=.5, churn_reduction_pp=2, fee_rate=.01, contribution_margin=.5, adoption=[1,1,1], baseline_churn=.1)
    def run_model(self, **kw):
        return evaluate({**self.s,**kw},100,100000,100,.1)
    def test_cohorts(self):
        a,_=self.run_model(); np.testing.assert_allclose(a.retained_stock_clients,[2,3.8,5.42]); np.testing.assert_allclose(a.average_retained_aum_rub,[1000,2900,4610])
    def test_npv(self):
        a,r=self.run_model(); expected=-100+sum((1500-210+x*.005)/1.1**i for i,x in enumerate([1000,2900,4610],1)); self.assertAlmostEqual(r['npv_rub'],expected)
    def test_no_churn(self):
        a,_=self.run_model(churn_reduction_pp=0); self.assertTrue((a.retention_contribution_rub==0).all())
    def test_no_realization(self):
        a,_=self.run_model(cash_realization=0); self.assertTrue((a.cash_savings_rub==0).all())
    def test_no_adoption(self):
        a,r=self.run_model(adoption=[0,0,0]); self.assertTrue((a.cash_flow_rub==-10).all()); self.assertTrue(np.isnan(r['payback_years']))
    def test_invalid(self):
        for kw in [dict(churn_reduction_pp=11),dict(cash_realization=1.1),dict(adoption=[-1]),dict(annual_fixed_cost=-1)]:
            with self.assertRaises(ValueError): self.run_model(**kw)
    def test_zero_cost(self):
        _,r=self.run_model(implementation_cost=0,annual_fixed_cost=0,ai_cost_per_interaction=0); self.assertTrue(np.isnan(r['roi_pct'])); self.assertEqual(r['payback_years'],0)
