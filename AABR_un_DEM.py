from __future__ import print_function, division
import os
import argparse
from qgis_helpers import get_raster_min_max, compute_area_per_threshold, create_contour_shapefile


def proper_ratio(s):
    s = str(s)
    if '.' in s:
        parts = s.split('.')
        return float(parts[0]) + float(parts[1][:2]) / (100 if len(parts[1][:2]) == 2 else 10)
    if ',' in s:
        parts = s.split(',')
        return float(parts[0]) + float(parts[1][:2]) / (100 if len(parts[1][:2]) == 2 else 10)
    try:
        return float(s)
    except:
        raise ValueError('balance ratio not a number')


def run_aabr(dem, out_folder, interval, br):
    """Run AABR and AA calculation.

    dem: path to raster
    out_folder: folder for outputs
    interval: integer altitude interval
    br: float balance ratio
    """
    mn, mx = get_raster_min_max(dem)
    try:
        maxalt = int(mx)
    except:
        maxalt = int(float(mx))
    maxalt = maxalt + interval
    try:
        minalt = int(mn)
    except:
        minalt = int(float(mn))
    minalt = minalt - interval

    planes = list(range(minalt, maxalt, interval))

    # areas for each plane (BELOW)
    segundovalor = compute_area_per_threshold(dem, planes, mode='BELOW')

    # list of mid-altitudes
    list_altitudes = []
    start_altitude = minalt + (interval / 2.0)
    while start_altitude > minalt and start_altitude < maxalt:
        list_altitudes.append(start_altitude)
        start_altitude = start_altitude + interval

    # AA Calculation
    superf_total = max(segundovalor)
    resta = [int(x) - int(y) for (x, y) in zip(segundovalor[1:], segundovalor[:-1])]
    multiplicacion = [int(x) * int(y) for (x, y) in zip(resta, list_altitudes)]
    finalmulti = sum(multiplicacion)
    resultAA = int(int(finalmulti) / int(superf_total))
    outlineAA = os.path.join(out_folder, os.path.splitext(os.path.basename(dem))[0] + "AA.shp")
    create_contour_shapefile(dem, outlineAA, [resultAA])

    # AABR Calculation
    refinf = minalt
    valores_multi = []
    valorAABR = [x * (y - refinf) for (x, y) in zip(resta, list_altitudes)]
    for valoracion in valorAABR:
        if valoracion < 0:
            valores_multi.append(int(valoracion * br))
        else:
            valores_multi.append(int(valoracion))
    valorAABRfinal = sum(valores_multi)
    while valorAABRfinal > 0:
        refinf = refinf + interval
        valores_multi = []
        valorAABR = [x * (y - refinf) for (x, y) in zip(resta, list_altitudes)]
        for valoracion in valorAABR:
            if valoracion < 0:
                valores_multi.append(valoracion * br)
            else:
                valores_multi.append(valoracion)
        valorAABRfinal = sum(valores_multi)
    result = refinf - (interval / 2.0)
    outline = os.path.join(out_folder, os.path.splitext(os.path.basename(dem))[0] + "AABR.shp")
    create_contour_shapefile(dem, outline, [result])
    return {
        'AA': resultAA,
        'AABR': result,
        'AA_shp': outlineAA,
        'AABR_shp': outline,
    }


def main():
    import argparse
    parser = argparse.ArgumentParser(description='AABR from DEM (QGIS/GDAL version)')
    parser.add_argument('dem')
    parser.add_argument('out_folder')
    parser.add_argument('interval', type=int)
    parser.add_argument('br')
    args = parser.parse_args()
    br = float(args.br)
    out = run_aabr(args.dem, args.out_folder, args.interval, br)
    print('Results:', out)


if __name__ == '__main__':
    main()

