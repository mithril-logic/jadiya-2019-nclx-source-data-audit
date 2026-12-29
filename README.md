# Source-data audit of Jadiya et al., Nature Communications 2019

**Author:** lordmaster (mithril-logic)

Pooja Jadiya, Devin W. Kolmetzky, Dhanendra Tomar, Antonio Di Meco, Alyssa A. Lombardi, Jonathan P. Lambert, Timothy S. Luongo, Marthe H. Ludtmann, Domenico Praticò & John W. Elrod. "Impaired mitochondrial calcium efflux contributes to disease progression in models of Alzheimer's disease." *Nature Communications*, 2019. DOI: [10.1038/s41467-019-11813-6](https://doi.org/10.1038/s41467-019-11813-6). [PMC6715724](https://pmc.ncbi.nlm.nih.gov/articles/PMC6715724/).

## Summary

The source data contain identical behavioral measurements under different mouse ages and genotypes, and repeated segments within mitochondrial calcium recordings. The duplicated behavioral values are also present in the published figures. The repeated calcium segments are copies of other parts of the same deposited traces: independent noisy measurements cannot reproduce dozens of consecutive multi-decimal values exactly. This audit describes the data and does not attribute intent to any individual.

A post on X on 28 December 2026 previously reported anomalies in Figs. 1f, 1i and 1m. The findings below concern other figures.

## 1. Behavioral data repeated across groups

Figure 2 concerns neuronal deletion of NCLX, with Camk2a-Cre controls. Figure 3 concerns neuronal overexpression of NCLX, with Camk2a-tTA controls. Supplementary Fig. 3 labels the reused values as Camk2a-tTA.

| Assay | First occurrence | Second occurrence | Identical values |
|---|---|---|---|
| Y-maze arm entries | Fig. 3e E3:E14 (9 mo, Camk2a-tTA) | Fig. 3e I3:I14 (12 mo, Camk2a-tTA) | 12/12 |
| Y-maze alternation (%) | Fig. 2d A3:A12 (6 mo, Camk2a-Cre) | Fig. 3d A3:A12 (6 mo, Camk2a-tTA) | 10/10 |
| Y-maze alternation (%) | Fig. 2d A3:A12 (6 mo, Camk2a-Cre) | Suppl. Fig. 3A A2:A11 (Camk2a-tTA) | 10/10 |
| Y-maze arm entries | Fig. 2e A3:A12 (6 mo, Camk2a-Cre) | Suppl. Fig. 3B A2:A11 (Camk2a-tTA) | 10/10 |
| Y-maze arm entries | Fig. 2e A15:A22 (6 mo, Camk2a-Cre) | Fig. 3e A3:A10 (6 mo, Camk2a-tTA) | 8/8 |
| Fear conditioning: training | Fig. 2f A3:A14 (6 mo, Camk2a-Cre) | Suppl. Fig. 3C A4:A15 (Camk2a-tTA) | 12/12 |
| Fear conditioning: contextual | Fig. 2g A3:A12 (6 mo, Camk2a-Cre) | Suppl. Fig. 3D A4:A13 (Camk2a-tTA) | 10/10 |
| Fear conditioning: cued | Fig. 2h A3:A14 (6 mo, Camk2a-Cre) | Suppl. Fig. 3E A4:A15 (Camk2a-tTA) | 12/12 |

In Fig. 3e, the 9-month and 12-month Camk2a-tTA controls have exactly the same 12 arm-entry counts in the same order: 7, 8, 10, 14, 12, 11, 14, 18, 18, 14, 12, 19. The fear-conditioning values are continuous freezing measurements, making coincidence still less plausible.

Vector graphics in the published PDF confirm that the source values were plotted:

| Published panel | Column | Points | Maximum absolute difference |
|---|---|---:|---:|
| Fig. 3e | A | 10 | 0.0118 |
| Fig. 3e | E | 12 | 0.0165 |
| Fig. 3e | I | 12 | 0.0165 |
| Fig. 3d | A | 10 | 0.0822 |
| Fig. 3d | E | 12 | 0.0764 |
| Fig. 3d | I | 12 | 0.0662 |
| Fig. 2d | A | 20 | 0.0975 |

![Behavioral reuse](figures/fig1_behavioral_reuse.png)

The paper does not state that these control measurements were shared between groups, and the figure captions describe each dot as an individual observation. Errors in assembling figures could explain some repeated blocks, but the pairs cannot represent independent measurements. Original behavioral records are needed to determine which values are correct.

## 2. Concern: Y-maze percentages incompatible with reported arm entries

The Methods define spontaneous alternation as total alternations / (total entries − 2) × 100. Alternations and entries are whole numbers, so percentage × (entries − 2) / 100 should be a whole number between zero and entries − 2.

Across the paired Y-maze panels, 203/253 row pairs give a possible integer alternation count.

| Percentage sheet | Column | Pairs with consistent alternation count |
|---|---|---:|
| Figure 2_D | A | 4/20 |
| Figure 2_D | B | 1/19 |
| Figure 2_D | F | 10/11 |
| Figure 3_D | E (9-month control) | 12/12 |
| Figure 3_D | I (12-month control) | 5/12 |
| Supplementary Figure 3_A | A | 2/10 |

All other checked groups are fully consistent.

![Y-maze consistency](figures/fig3_ymaze_consistency.png)

The 9-month Camk2a-tTA arm entries fit the 9-month alternation percentages. The same arm entries, copied to the 12-month group, fail to fit 7 of the 12 corresponding percentages. The ten alternation percentages shared by Fig. 2d and Fig. 3d are all consistent with the 6-month arm entries in Fig. 3e (10/10).

Independent sorting or omitted rows could also break the pairing between percentage and entry columns. The stored percentages have enough decimal precision that rounding does not explain the non-integer counts.

## 3. Repeated segments in calcium retention capacity traces

Figs. 1k, 5a and 5c are described as representative recordings of mitochondrial calcium retention capacity.

| Source-data sheet and column | First segment | Second segment | Identical values |
|---|---|---|---|
| Figure 1_K C (Con + Ad-NCLX) | rows 2708–2809 (902.3–936.0 s) | rows 3010–3111 (1003.0–1036.6 s) | 102/102 |
| Figure 5_A C (3xTg-AD x Camk2a-Cre) | rows 129–184 (444.9–637.4 s) | rows 185–240 (640.9–833.3 s) | 56/56 |
| Figure 5_C B (Camk2a-tTA) | rows 101–156 (346.8–539.4 s) | rows 129–184 (444.9–637.4 s) | 56/56 |

All 102 values in the Fig. 1k segment are distinct from one another. The Fig. 5 segments also contain shorter repeated cycles.

The table below counts points covered by a later occurrence of a sequence of at least 8 consecutive values, where each window contains at least 4 distinct values.

| Sheet | Column | Group | Points covered by later copies |
|---|---|---|---:|
| Figure 1_K | B | Con | 0/3585 (0.0%) |
| Figure 1_K | C | Con + Ad-NCLX | 602/3585 (16.8%) |
| Figure 1_K | D | APPswe | 0/3585 (0.0%) |
| Figure 1_K | E | APPswe + Ad-NCLX | 0/3585 (0.0%) |
| Figure 5_A | B | Camk2a-Cre | 104/509 (20.4%) |
| Figure 5_A | C | 3xTg-AD x Camk2a-Cre | 208/513 (40.5%) |
| Figure 5_A | D | 3xTg-AD x NCLXfl/flx Camk2a-Cre | 0/513 (0.0%) |
| Figure 5_C | B | Camk2a-tTA | 56/513 (10.9%) |
| Figure 5_C | C | 3xTg-AD x Camk2a-tTA | 216/513 (42.1%) |
| Figure 5_C | D | 3x-Tg-AD x TRE-NCLX x Camk2a-tTA | 99/513 (19.3%) |

The published PDF curves were compared with the source data by mapping the first and last points of each curve to the start and end of the deposited recording:

| Sheet | Column | Correlation | Median absolute difference |
|---|---|---:|---:|
| Figure 1_K | C | 0.9936 | 0.0448 |
| Figure 5_A | C | 0.9998 | 0.0030 |
| Figure 5_C | B | 0.7509 | 0.0704 |

![Repeated calcium traces](figures/fig2_repeated_calcium_traces.png)

The published Fig. 1k and Fig. 5a curves agree with the source data, including the repeated portions. The published Fig. 5c black curve has similar peaks but does not align with its deposited trace under the same mapping. This is an additional concern of undetermined cause; the Fig. 5c repetition is established for the source data only.

Repeated calcium boluses can produce cycles of similar shape. They do not reproduce the same fluctuating values exactly across dozens of consecutive points.

## 4. Previously reported Fig. 1m

In Figure 1_M, E2:E752 equals D2:D752 × 0.973129 for all 751 rows (maximum absolute error 5.09e-07). This reproduces a previously reported observation.

## Prior public discussion

Checked on 29 December 2026: PubPeer returned no comments for this paper, and Crossref and Europe PMC listed no correction or retraction. Searches of X, Retraction Watch, For Better Science and the general web found the earlier X post and a repost concerning Fig. 1, but no earlier report of the behavioral or calcium-retention findings described here.

## Data and checksums

See [data/MANIFEST.md](data/MANIFEST.md) and [data/SHA256SUMS](data/SHA256SUMS).

## Reproducing

Requires Python 3 and Poppler utilities (pdftocairo, and pdftoppm for figures).

~~~bash
pip install -r scripts/requirements.txt
python3 scripts/reproduce.py
python3 scripts/reproduce.py --figures
~~~

The script verifies the checksums, recomputes the results and writes results.json. It exits with status 0 only if all 63 checks pass.

## Repository layout

- README.md: this write-up
- data/: unmodified source files, manifest and checksums
- figures/: evidence figures
- scripts/: reproduction script and dependencies
- results.json: computed results
