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
        raise ValueError('ratio not a number')


def run_aar(dem, out_folder, interval, ratio):
    """Run AAR and MGE calculation.

    dem: raster path
    out_folder: output folder
    interval: integer
    ratio: float (e.g. 0.7)
    """
    mn, mx = get_raster_min_max(dem)
    maxalt = int(mx) + interval
    minalt = int(mn) - interval

    planes = list(range(minalt, maxalt, interval))
    primervalor = list(planes)
    segundovalor = compute_area_per_threshold(dem, planes, mode='ABOVE')
    dictionary = dict(zip(primervalor, segundovalor))
    superf_total = max(segundovalor)
    ELA = superf_total * ratio
    kurowski = superf_total * 0.5

    superf_en_ELA = [v for v in segundovalor if v <= ELA]
    superf_kurowski = [v for v in segundovalor if v <= kurowski]

    ela = max(superf_en_ELA) if superf_en_ELA else None
    kur = max(superf_kurowski) if superf_kurowski else None

    results = {}
    if ela is not None:
        elaok = None
        for altitudes, superficies in dictionary.items():
            if superficies == ela:
                elaok = altitudes + (interval / 2.0)
                break
        if elaok is not None:
            outline = os.path.join(out_folder, os.path.splitext(os.path.basename(dem))[0] + "AAR.shp")
            create_contour_shapefile(dem, outline, [elaok])
            results['AAR'] = elaok

    if kur is not None:
        kurok = None
        for altitudes, superficies in dictionary.items():
            if superficies == kur:
                kurok = altitudes + (interval / 2.0)
                break
        if kurok is not None:
            outline2 = os.path.join(out_folder, os.path.splitext(os.path.basename(dem))[0] + "MGE.shp")
            create_contour_shapefile(dem, outline2, [kurok])
            results['MGE'] = kurok

    return results


def main():
    import argparse
    parser = argparse.ArgumentParser(description='AAR from DEM (QGIS/GDAL version)')
    parser.add_argument('dem')
    parser.add_argument('out_folder')
    parser.add_argument('interval', type=int)
    parser.add_argument('ratio')
    args = parser.parse_args()
    ratio = float(args.ratio)
    res = run_aar(args.dem, args.out_folder, args.interval, ratio)
    print('Results:', res)


if __name__ == '__main__':
    main()

