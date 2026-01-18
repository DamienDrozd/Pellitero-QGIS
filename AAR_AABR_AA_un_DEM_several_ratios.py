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


def run_ratios(dem, out_folder, interval, ratioAARandInterval, ratioAABRandInterval):
    """Run AAR/AABR/AA for several ratios and write outputs.

    dem: raster path
    out_folder: output folder
    interval: int
    ratioAARandInterval: string 'min max step'
    ratioAABRandInterval: string 'min max step'
    """
    files = out_folder
    my_list = ratioAARandInterval.split()
    minratio = int(proper_ratio(my_list[0]) * 1000)
    maxratio = int(proper_ratio(my_list[1]) * 1000)
    intervalAAR = int(proper_ratio(my_list[2]) * 1000)
    maxratio = maxratio + intervalAAR

    my_list2 = ratioAABRandInterval.split()
    minAABR = int(proper_ratio(my_list2[0]) * 1000)
    maxAABR = int(proper_ratio(my_list2[1]) * 1000)
    intervalAABR = int(proper_ratio(my_list2[2]) * 1000)
    maxAABR = maxAABR + intervalAABR

    mn, mx = get_raster_min_max(dem)
    maxalt = int(mx) + interval
    minalt = int(mn) - interval

    basename = os.path.splitext(os.path.basename(dem))[0]
    nombreOut = os.path.join(files, basename + "_output.txt")
    nombreshp = os.path.join(files, basename + "ELAs.shp")
    listELAS = []

    planes = list(range(minalt, maxalt, interval))
    primervalor = list(planes)
    segundovalor = compute_area_per_threshold(dem, planes, mode='ABOVE')
    dictionary = dict(zip(primervalor, segundovalor))
    superf_total = max(segundovalor)

    with open(nombreOut, 'a') as r:
        print(("Values for DEM %s" % basename), file=r)
        for ratio in range(minratio, maxratio, intervalAAR):
            ratiook = ratio / 1000.0
            ELA = superf_total * ratiook
            superf_en_ELA = [v for v in segundovalor if v <= ELA]
            ela = max(superf_en_ELA)
            for altitudes, superficies in dictionary.items():
                if superficies == ela:
                    elaok = altitudes + (interval / 2.0)
                    listELAS.append(int(elaok))
                    print(("The ELA AAR at ratio %r is: %r" % (ratiook, altitudes)), file=r)
                    break

        kurowski = superf_total * 0.5
        superf_kurowski = [v for v in segundovalor if v <= kurowski]
        kur = max(superf_kurowski)
        for altitudes, superficies in dictionary.items():
            if superficies == kur:
                elaok = altitudes + (interval / 2.0)
                listELAS.append(int(elaok))
                print(("The ELA MGE is: %r" % (altitudes)), file=r)

    # AA and AABR (BELOW)
    planes_below = list(range(minalt, maxalt, interval))
    segundovalor_below = compute_area_per_threshold(dem, planes_below, mode='BELOW')
    lista_altitudes = []
    altura_inicial = minalt + (interval / 2.0)
    while altura_inicial > minalt and altura_inicial < maxalt:
        lista_altitudes.append(altura_inicial)
        altura_inicial = altura_inicial + interval

    superf_total_below = max(segundovalor_below)
    resta = [int(x) - int(y) for (x, y) in zip(segundovalor_below[1:], segundovalor_below[:-1])]
    multiplicacion = [int(x) * int(y) for (x, y) in zip(resta, lista_altitudes)]
    finalmulti = sum(multiplicacion)
    resultAA = int(int(finalmulti) / int(superf_total_below))
    listELAS.append(resultAA)
    with open(nombreOut, 'a') as r:
        print(("The ELA AA is: %r" % (resultAA)), file=r)

        for ratio in range(minAABR, maxAABR, intervalAABR):
            br = ratio / 1000.0
            refinf = minalt
            valores_multi = []
            valorAABR = [x * (y - refinf) for (x, y) in zip(resta, lista_altitudes)]
            for valoracion in valorAABR:
                if valoracion < 0:
                    valores_multi.append(int(valoracion * br))
                else:
                    valores_multi.append(int(valoracion))
            valorAABRfinal = sum(valores_multi)
            while valorAABRfinal > 0:
                refinf = refinf + interval
                valores_multi = []
                valorAABR = [x * (y - refinf) for (x, y) in zip(resta, lista_altitudes)]
                for valoracion in valorAABR:
                    if valoracion < 0:
                        valores_multi.append(valoracion * br)
                    else:
                        valores_multi.append(valoracion)
                valorAABRfinal = sum(valores_multi)
            result = refinf - (interval / 2.0)
            listELAS.append(int(result))
            print(("The ELA AABR at ratio %r is: %r" % (br, result)), file=r)

    create_contour_shapefile(dem, nombreshp, listELAS)
    print("ELAs written to:", nombreOut)


def main():
    import argparse
    parser = argparse.ArgumentParser(description='AAR/AABR/AA from DEM for several ratios (QGIS/GDAL)')
    parser.add_argument('dem')
    parser.add_argument('out_folder')
    parser.add_argument('interval', type=int)
    parser.add_argument('ratioAARandInterval')
    parser.add_argument('ratioAABRandInterval')
    args = parser.parse_args()
    run_ratios(args.dem, args.out_folder, args.interval, args.ratioAARandInterval, args.ratioAABRandInterval)


if __name__ == '__main__':
    main()

