from __future__ import print_function, division
import os
import argparse
import numpy as np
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


def find_rasters_in_workspace(ws):
    exts = ('.tif', '.tiff', '.img', '.vrt')
    rasters = [f for f in os.listdir(ws) if f.lower().endswith(exts)]
    return rasters


def run_batch(workspace, interval, ratioAARandInterval, ratioAABRandInterval):
    jj = workspace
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

    rasters = find_rasters_in_workspace(jj)
    nombreOut = os.path.join(jj, "ELA_values_AAR_and_AABR.txt")

    osmaAllAAR = []
    osmaAllAABR = []

    for raster in rasters:
        raster_path = os.path.join(jj, raster)
        basename = os.path.splitext(raster)[0]

        mn, mx = get_raster_min_max(raster_path)
        maxalt = int(mx) + interval
        minalt = int(mn) - interval

        primervalor = list(range(minalt, maxalt, interval))

        osmaAARratios = []
        osmaAABRratios = []
        osmaAARvalues = []
        osmaAABRvalues = []
        listELAS = []

        # AAR (ABOVE)
        segundovalor = compute_area_per_threshold(raster_path, primervalor, mode='ABOVE')
        dictionary = dict(zip(primervalor, segundovalor))
        superf_total = max(segundovalor)

        with open(nombreOut, 'a') as r:
            print(("Values for raster %s" % raster), file=r)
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
                        osmaAARratios.append(ratiook)
                        osmaAARvalues.append(altitudes)
                        break

            kurowski = superf_total * 0.5
            superf_kurowski = [v for v in segundovalor if v <= kurowski]
            kur = max(superf_kurowski)
            for altitudes, superficies in dictionary.items():
                if superficies == kur:
                    elaok = altitudes + (interval / 2.0)
                    listELAS.append(int(elaok))
                    print(("The ELA MGE is: %r" % (altitudes)), file=r)

        # AABR & AA (BELOW)
        planes_below = list(range(minalt, maxalt, interval))
        segundovalor_below = compute_area_per_threshold(raster_path, planes_below, mode='BELOW')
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
                osmaAABRratios.append(br)
                osmaAABRvalues.append(result)

        create_contour_shapefile(raster_path, os.path.join(jj, basename + "ELAs.shp"), listELAS)

        osmaAAR = dict(zip(osmaAARratios, osmaAARvalues))
        osmaAllAAR.append(osmaAAR)
        osmaAABR = dict(zip(osmaAABRratios, osmaAABRvalues))
        osmaAllAABR.append(osmaAABR)

    # aggregate Osmaston results
    averageAAR = []
    stdAAR = []
    ratiosAAR = []
    averageAABR = []
    stdAABR = []
    ratiosAABR = []

    for rat in range(minratio, maxratio, intervalAAR):
        goodratio = rat / 1000.0
        ratiosAAR.append(goodratio)
        ela = []
        for value in osmaAllAAR:
            ela.append(value.get(goodratio))
        media = np.mean(ela)
        avr = np.std(ela)
        averageAAR.append(media)
        stdAAR.append(avr)

    for rat in range(minAABR, maxAABR, intervalAABR):
        goodratio = rat / 1000.0
        ratiosAABR.append(goodratio)
        ela = []
        for value in osmaAllAABR:
            ela.append(value.get(goodratio))
        media = np.mean(ela)
        avr = np.std(ela)
        averageAABR.append(media)
        stdAABR.append(avr)

    minstdAAR = min(stdAAR)
    minstdAABR = min(stdAABR)

    indexAAR = stdAAR.index(minstdAAR)
    indexAABR = stdAABR.index(minstdAABR)

    with open(nombreOut, 'a') as last:
        print(("The minimum standard deviation ELA for AAR method is %r meters at a ratio of %r and an average of %r meters" % (int(minstdAAR), (ratiosAAR[indexAAR]), (averageAAR[indexAAR]))), file=last)
        print(("The minimum standard deviation ELA for AABR method is %r meters at a ratio of %r and an average of %r meters" % (int(minstdAABR), (ratiosAABR[indexAABR]), (averageAABR[indexAABR]))), file=last)
        print(("For Osmaston (2006) ELA retrieval, user is advised to assume that all glaciers included are coetaneous"), file=last)


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Process multiple rasters for Osmaston ELA (QGIS/GDAL)')
    parser.add_argument('workspace')
    parser.add_argument('interval', type=int)
    parser.add_argument('ratioAARandInterval')
    parser.add_argument('ratioAABRandInterval')
    args = parser.parse_args()
    run_batch(args.workspace, args.interval, args.ratioAARandInterval, args.ratioAABRandInterval)


if __name__ == '__main__':
    main()
