# Statistical review — stage 1

Churn uses all randomized synthetic clients (intention-to-treat). The generator uses the same monthly churn probability in both arms. Fisher's exact test and an approximate unpooled Wald interval describe this simulated sample, not real AI impact. Sample size planning uses the observed synthetic control rate as an illustrative baseline, equal allocation and a two-sided 5% test; real pilot planning requires an independently measured baseline and attrition allowance.

Operational metrics use equal-weighted client averages among reached clients. Bootstrap resamples clients within each arm (4,000 draws); Welch tests and Holm correction cover four exploratory endpoints. Reached-client selection may be post-assignment, so these estimates are not unconditional causal effects. Operational differences are built into the generator. Response latency is not active staff time. Suitability flags are simulated, not a compliance validation.

Financial model and dashboard have not been revised in this stage. Existing financial scenarios are unchanged. The original academic contribution remains unverified.

Run `bash run_pipeline.sh` then `python -m unittest discover -s tests -v`.
