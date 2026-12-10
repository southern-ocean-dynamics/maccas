"""Grid multibeam XYZ soundings from a CSIRO NCMI (MNF) data request onto a regular lon-lat grid.

The data request (zip, or the unpacked folder) holds one text file per survey line in [Survey]/xyz/, with columns
    Lat (DD), Long (DD), Depth (Proc) [m, positive down], Depth TPU [m], Pos TPU [m]
comma- or space-delimited. Soundings are binned line by line (straight from the zip, no unpacking; low memory),
and per grid cell the
count, mean, standard deviation, minimum and maximum of the processed depth, and the mean depth TPU, are kept.
Output is NetCDF with height (positive up, as AusBathyTopo) and the binning statistics.

Usage:
    python grid_multibeam.py ZIPFILE_OR_DIR OUTFILE [--res 100] [--extent W E S N] [--max-tpu M]
"""
import argparse
import datetime
import os
import zipfile

import numpy as np
import pandas as pd
import xarray as xr

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('zipfile', help='data-request zip, or a folder holding the [Survey]/xyz/*.txt files')
p.add_argument('outfile')
p.add_argument('--res', type=float, default=100., help='approximate grid spacing in m (default 100)')
p.add_argument('--extent', type=float, nargs=4, metavar=('W', 'E', 'S', 'N'), default=None,
               help='grid extent in degrees (default: from the soundings)')
p.add_argument('--max-tpu', type=float, default=None, help='drop soundings with Depth TPU above this (m)')
args = p.parse_args()

names_all = ['lat', 'lon', 'depth', 'tpu', 'pos_tpu']
if os.path.isdir(args.zipfile):
    root = args.zipfile
    names = sorted(os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) for f in fs
                   if f.lower().endswith('.txt') and '/xyz/' in '/' + os.path.join(os.path.relpath(d, root), '').lower())
    opener = lambda n: open(os.path.join(root, n), 'rb')
else:
    z = zipfile.ZipFile(args.zipfile)
    names = sorted(n for n in z.namelist() if n.lower().endswith('.txt') and '/xyz/' in n.lower())
    opener = z.open
survey = names[0].split('/')[0]


def lines():
    for n in names:
        with opener(n) as f:
            sep = ',' if b',' in f.readline() else r'\s+'   # header names contain spaces: skip it, name by position
            try:
                df = pd.read_csv(f, sep=sep, header=None, names=names_all, usecols=[0, 1, 2, 3], dtype='f8').dropna()
            except pd.errors.EmptyDataError:   # line without soundings
                continue
        if args.max_tpu is not None:
            df = df[df.tpu <= args.max_tpu]
        yield n, df


# extent: first pass over the data (only lat/lon bounds), unless given
if args.extent is None:
    W, E, S, N = np.inf, -np.inf, np.inf, -np.inf
    for n, df in lines():
        if len(df):
            W, E = min(W, df.lon.min()), max(E, df.lon.max())
            S, N = min(S, df.lat.min()), max(N, df.lat.max())
    W, E, S, N = np.floor(W * 100) / 100, np.ceil(E * 100) / 100, np.floor(S * 100) / 100, np.ceil(N * 100) / 100
else:
    W, E, S, N = args.extent

# grid: dlat from the resolution, dlon so that cells are about square at the central latitude
R = 6371e3
dlat = np.round(np.rad2deg(args.res / R), 5)
dlon = np.round(dlat / np.cos(np.deg2rad(0.5 * (S + N))), 5)
nx, ny = int(np.ceil((E - W) / dlon)), int(np.ceil((N - S) / dlat))
lon = W + dlon * (np.arange(nx) + 0.5)
lat = S + dlat * (np.arange(ny) + 0.5)
print(f'{survey}: {len(names)} lines, grid {nx} x {ny}, dlon {dlon}, dlat {dlat}, extent {W} {E} {S} {N}')

cnt = np.zeros(ny * nx, 'i4')
s1 = np.zeros(ny * nx, 'f8')
s2 = np.zeros(ny * nx, 'f8')
st = np.zeros(ny * nx, 'f8')
zmin = np.full(ny * nx, np.inf)
zmax = np.full(ny * nx, -np.inf)
nsound = 0
for k, (n, df) in enumerate(lines()):
    i = np.floor((df.lon.values - W) / dlon).astype(int)
    j = np.floor((df.lat.values - S) / dlat).astype(int)
    ok = (i >= 0) & (i < nx) & (j >= 0) & (j < ny)
    idx = j[ok] * nx + i[ok]
    d = df.depth.values[ok]
    cnt += np.bincount(idx, minlength=ny * nx).astype('i4')
    s1 += np.bincount(idx, d, minlength=ny * nx)
    s2 += np.bincount(idx, d * d, minlength=ny * nx)
    st += np.bincount(idx, df.tpu.values[ok], minlength=ny * nx)
    np.minimum.at(zmin, idx, d)
    np.maximum.at(zmax, idx, d)
    nsound += ok.sum()
    if k % 50 == 0:
        print(f'  {k + 1}/{len(names)} lines, {nsound / 1e6:.1f} M soundings', flush=True)

with np.errstate(invalid='ignore', divide='ignore'):
    mean = s1 / cnt
    std = np.sqrt(np.maximum(s2 / cnt - mean ** 2, 0) * cnt / (cnt - 1))
    tpu = st / cnt
has = cnt > 0
std[cnt < 2] = np.nan
zmin[~has], zmax[~has] = np.nan, np.nan


def grid(a, dtype='f4'):
    return a.reshape(ny, nx).astype(dtype)


dims = ('lat', 'lon')
ds = xr.Dataset(
    dict(height=(dims, -grid(mean), dict(standard_name='height_above_mean_sea_level', units='m', positive='up',
                                         long_name='Bathymetry, mean of processed multibeam soundings in the cell')),
         depth_std=(dims, grid(std), dict(units='m', long_name='Standard deviation of soundings in the cell')),
         depth_min=(dims, grid(zmin), dict(units='m', long_name='Shallowest sounding in the cell (depth, positive down)')),
         depth_max=(dims, grid(zmax), dict(units='m', long_name='Deepest sounding in the cell (depth, positive down)')),
         depth_tpu=(dims, grid(tpu), dict(units='m', long_name='Mean total propagated uncertainty of depth in the cell')),
         count=(dims, grid(cnt, 'i4'), dict(units='1', long_name='Number of soundings in the cell'))),
    coords=dict(lon=('lon', lon, dict(standard_name='longitude', long_name='longitude', units='degrees_east', axis='X')),
                lat=('lat', lat, dict(standard_name='latitude', long_name='latitude', units='degrees_north', axis='Y'))))
ds.attrs = dict(
    Conventions='CF-1.8',
    title=f'{survey} Kongsberg EM122 multibeam bathymetry, gridded at about {args.res:g} m',
    institution='CSIRO Marine National Facility (MNF); data from NCMI Information and Data Centre',
    source=f'{os.path.basename(args.zipfile)}: {len(names)} processed XYZ line files, {nsound} soundings',
    license='Creative Commons Attribution 4.0 International (CC BY 4.0)',
    acknowledgement=f'Data collected on voyage {survey} of RV Investigator, granted by the Marine National Facility',
    history=f'{datetime.date.today()}: cell mean of soundings (bin averaging), dlon {dlon}, dlat {dlat} deg'
            + (f', soundings with Depth TPU > {args.max_tpu} m removed' if args.max_tpu else '')
            + ' with maccas/scripts/grid_multibeam.py')
enc = {v: dict(zlib=True, complevel=4) for v in ds.data_vars}
ds.to_netcdf(args.outfile, encoding=enc)
print(f'{nsound} soundings in {has.sum()} cells ({has.mean() * 100:.1f}% of the grid) -> {args.outfile}')
