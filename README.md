# Satellite comparison of Gaussian-mixture LSTM water vapour estimates

This repository presents the downstream satellite comparison for a collaborative study of high-resolution integrated water vapour (IWV). Duo Wang generated the upstream GM-LSTM data products. Lingke Wang used those products for the subsequent satellite inter-comparison and data-fusion experiments.

The workflow starts from precomputed, collocated IWV fields. It computes relative differences and robust summaries and includes a notebook for mapping MODIS and Fengyun cases.

## Quick start

```bash
python -m pip install numpy
python notebooks/run_comparison.py testdata outputs/summary.txt
```

The input folder contains one synthetic example with two rows. The summary lists UTC year, day of year, time, the Hodges–Lehmann location estimate and interquartile range for each input file. The final line gives the row count and the unweighted means of the per-file statistics. Relative differences are reported as fractions.

## Run with authorised inputs

Install the packages in `requirements.txt` and open the notebook in Jupyter. Set `IWV_DATA_ROOT` before starting Jupyter, or edit the configuration cell. Place the required precomputed fields under `gmlstm_him_output` in that root, following the product, site, season and resolution paths in the notebook. Use a writable copy of the input tree for summaries and maps. Supply any Cartopy reference assets from an authorised local cache for offline use.

Keep `satellite_statistics.py` alongside the notebook. The summary command reads whitespace-delimited collocation tables with at least eight columns. The file name starts with `YYYYDDD_HHMM` in UTC. With one-based column numbers, the adjusted GM-LSTM IWV is `column 8 × column 5 / column 6`, and the relative difference is `(column 3 − adjusted IWV) / adjusted IWV`. For scenes above 10,000 rows, the command uses the archived sampling rule and a configurable seed (`--seed`, default 42). Run `python -B notebooks/synthetic_check.py` to check the synthetic results.

## Citation

Wang, L., Wang, D., Awange, J., & Kutterer, H. (2025). High-Resolution Integrated Water Vapor Estimation Using the Gaussian Mixed Long Short-Term Memory Network: A Satellite-Based Intercomparison and Data Fusion. *IEEE Transactions on Geoscience and Remote Sensing*, 63, 4113420. [DOI](https://doi.org/10.1109/TGRS.2025.3638337)
