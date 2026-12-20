import unittest
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import fisher_exact
ROOT=Path(__file__).resolve().parents[1]
class TestStatistics(unittest.TestCase):
    def test_churn_reconciliation(self):
        c=pd.read_csv(ROOT/'data/synthetic/clients.csv')
        m=pd.read_csv(ROOT/'data/synthetic/client_monthly.csv')
        x=c.merge(m.groupby('client_id',as_index=False).churned.sum(),on='client_id',validate='one_to_one')
        g=x.groupby('experiment_group').churned.agg(['sum','size'])
        r=pd.read_csv(ROOT/'reports/tables/experiment_churn_results.csv').iloc[0]
        a,b=g.loc['AI'],g.loc['Control']
        self.assertAlmostEqual(r.effect_pp,100*(a['sum']/a['size']-b['sum']/b['size']))
        self.assertAlmostEqual(r.p_value,fisher_exact([[a['sum'],a['size']-a['sum']],[b['sum'],b['size']-b['sum']]])[1])
    def test_client_aggregation(self):
        i=pd.read_csv(ROOT/'data/synthetic/interactions.csv')
        r=pd.read_csv(ROOT/'reports/tables/client_interaction_outcomes.csv').set_index('client_id').sort_index()
        self.assertTrue(r.index.is_unique)
        np.testing.assert_allclose(r.response_minutes,i.groupby('client_id').response_minutes.mean())
        self.assertEqual(r.interactions.sum(),len(i))
    def test_adjustment(self):
        r=pd.read_csv(ROOT/'reports/tables/experiment_client_operational.csv').sort_values('p_value')
        self.assertTrue((r.holm_p_value>=r.p_value-1e-14).all())
        self.assertTrue(r.holm_p_value.is_monotonic_increasing)
    def test_sample_size(self):
        r=pd.read_csv(ROOT/'reports/tables/experiment_sample_size.csv')
        for _,g in r.groupby('power'):
            self.assertTrue(g.sort_values('mde_pp').clients_per_group.is_monotonic_decreasing)
        self.assertTrue((r.total_clients==2*r.clients_per_group).all())
if __name__=='__main__': unittest.main()
