# Research voyage (IN2027v02) - Characterising the newly expanded Macquarie Island Marine Park

Planning maps for the four research areas of IN2027v02, with bathymetry, the Subantarctic Front (SAF) and Polar Front (PF), and existing multibeam surveys. The maps are made in [notebooks/01_overview-map.ipynb](notebooks/01_overview-map.ipynb), the SWOT pass predictions in [notebooks/02_swot-passes.ipynb](notebooks/02_swot-passes.ipynb); figures are saved in [figs/](figs/) (set `savefig = True`).

## Figures

### Overview
AusBathyTopo 250 m bathymetry over the regional domain (137-163°E, 60-48°S), with the SAF (ADT 0.2 m) and PF (ADT -0.62 m) as the 1993-2024 mean (solid, labelled) and mean ± 1 standard deviation (dashed), in dark grey, and the four research areas (orange-red).

![Overview map](figs/overview-map.png)

### Close-ups of the research areas
Left: AusBathyTopo 250 m with isobaths. Right: all available multibeam grids over faded AusBathyTopo (finest on top). Fronts and research areas as in the overview. PlateCarree with the aspect ratio corrected for latitude.

**Research Area 1** (SAF; multibeam: AUSTREA2, RS9401)

![Research Area 1](figs/research-area-1.png)

**Research Area 2** (Macquarie Island; multibeam: AUSTREA2, RS9401, IN2020_V06, TAN2021_V01)

![Research Area 2](figs/research-area-2.png)

**Research Area 3** (PF; multibeam: AUSTREA2, RS9401)

![Research Area 3](figs/research-area-3.png)

**Research Area 4 and the SOFE CPIES array** (PF, with thin black mean ADT contours every 0.1 m; multibeam: AUSTREA2, IN2023_V07)

![Research Area 4](figs/research-area-4.png)

Note: IN2023_V07 is not in AusBathyTopo 2026. Around Research Area 4, where AusBathyTopo comes from a pre-generated grid (most of the area), it is about 250 m too shallow compared with the IN2023_V07 multibeam (median difference -251 m, rms 363 m); where AusBathyTopo is based on multibeam the two agree (median 5 m).

### SWOT passes during the voyage
[notebooks/02_swot-passes.ipynb](notebooks/02_swot-passes.ipynb) predicts the SWOT passes over the four research areas and the Polar Front transit (RA3 to RA4) for the voyage schedule, set as arrival and departure times (UTC) at each research area so it can be updated during the voyage: which passes fall while we are at each area, near misses within 3 days, coverage of each area by the KaRIn swaths (10-60 km from nadir), a timeline, and maps of the swaths and nadir tracks. Passes and times from CNES [altimetry-search](https://github.com/CNES/search_swot); checked against real SWOT L2 granule start times (2023-2026), its times are good to a few seconds.

Timeline of the passes over each target (filled: ascending, open: descending; size: coverage of the target), with the time on site shaded:

![SWOT passes timeline](figs/swot-passes-timeline.png)

Swaths (10-60 km from nadir) and nadir tracks of the passes while we are at each target:

![SWOT passes on site](figs/swot-passes-on-site.png)

## TODO
- [ ] Add the multibeam data of the IN2018 voyage (waiting to hear from MNF to obtain the data).
- [ ] Add the new multibeam track over the SEIR ridge that fills in the data gaps (waiting to hear from MNF).

## Data

Data files are in `data/`. Only the `metadata.txt` files and the small CSV tables are in the repository (see `.gitignore`); the bathymetry, multibeam and SSH files (up to a few GB) have to be downloaded from the sources below.

### Multibeam bathymetry (`data/bathymetry/multibeam/`)
Each survey folder holds a `metadata.txt` with the link to its metadata record.

This is a good resource for visualizing the data in a more interactive way, where you can add different layers of multibeam data from different surveys.\
[Geoscience Australia Portal](https://portal.ga.gov.au/)

| Survey | Grid | Area | Metadata |
|---|---|---|---|
| AUSTREA2 (NO L'Atalante, 2000, Simrad EM120) | GeoTIFFs at 280, 360 and 440 m, lon-lat (the tiles off Tasmania and New Zealand removed) | Macquarie Ridge, Research Areas 1-3; north of Research Area 4 | [GA 147364](http://pid.geoscience.gov.au/dataset/ga/147364) ([metadata.txt](data/bathymetry/multibeam/austrea2/metadata.txt)) |
| RS9401 (1994) | three GeoTIFF tiles 128 m, UTM 57S and 58S | Macquarie Ridge, Research Areas 1-3 | [GA portal](https://portal.ga.gov.au/metadata/8ec346be-033a-410c-a4b1-aaa542158389) ([metadata.txt](data/bathymetry/multibeam/rs9401/metadata.txt)) |
| TAN2021_V01 | GeoTIFF 10 m, UTM 57S | Ridge north of Macquarie Island (Research Area 2) | [GA portal](https://portal.ga.gov.au/metadata/9d9462ae-dba3-4544-be2a-fb34b4d55b03) ([metadata.txt](data/bathymetry/multibeam/tan2021_v01/metadata.txt)) |
| IN2023_V07 (RV Investigator, 2023, Kongsberg EM122) | AusSeabed GeoTIFF 128 m, UTM 56S; processed XYZ soundings gridded at 100 m with [scripts/grid_multibeam.py](scripts/grid_multibeam.py) | Research Area 4 | [GA portal](https://portal.ga.gov.au/metadata/b9e1e2ab-b316-4a80-b161-0ec261a0bad1) ([metadata.txt](data/bathymetry/multibeam/in2023_v07/metadata.txt)) |
| IN2020_V06 (RV Investigator, 2020, Kongsberg EM122) | processed XYZ soundings (NCMI, 524 lines) gridded at 100 m with [scripts/grid_multibeam.py](scripts/grid_multibeam.py) over 156.5-160.5°E, 56.5-52.5°S (the transit lines from Tasmania left out) | Around Macquarie Island, 82% of Research Area 2 | [GA portal](https://portal.ga.gov.au/metadata/f959d31d-560b-4e4d-bae9-f1fc587bb96f) ([metadata.txt](data/bathymetry/multibeam/in2020_v06/metadata.txt)) |

IN2020_V06 and IN2023_V07 XYZ data: CSIRO Marine National Facility (MNF), via the NCMI Information and Data Centre, CC BY 4.0. Our IN2023_V07 100 m grid agrees with the AusSeabed 128 m grid to 7 m rms and also covers the lines south of 56.2°S.

### Other data
- `data/bathymetry/AusBathyTopo_Australia_2026_250m_Clip_regional.nc`: AusBathyTopo (Australia) 2026 250 m (Geoscience Australia), clipped to 135-167°E, 60-42°S from the GeoTIFF in `data/bathymetry/AusBathyTopo_Australia_2026_250m/`.
- `data/ssh/cmems-adt_1993-2024_mean-std_n-48_s-60_w137_e163.nc`: time mean and standard deviation of daily CMEMS DUACS absolute dynamic topography, 1993-2024, for the SAF and PF contours.
- `data/waypoints/research-areas.csv`: corner waypoints of Research Areas 1-4.
- `data/cpies/sofe-cpies-locations.csv`: SOFE CPIES sites, from the `ema-seir-pf` repository.
- `data/swot/sad/SWOT_science_orbit.nc`: SWOT science orbit file (AVISO), downloaded by altimetry-search on first use.
