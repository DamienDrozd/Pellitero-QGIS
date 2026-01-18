from __future__ import print_function, division
import os
try:
    import numpy as np
except Exception:
    np = None
try:
    from osgeo import gdal, ogr, osr
except Exception:
    gdal = ogr = osr = None


def get_raster_min_max(raster_path):
    if gdal is None:
        raise ImportError('GDAL Python bindings are required (osgeo)')
    ds = gdal.Open(raster_path)
    if ds is None:
        raise IOError("Cannot open raster %s" % raster_path)
    band = ds.GetRasterBand(1)
    arr = band.ReadAsArray().astype(float)
    nod = band.GetNoDataValue()
    if nod is not None:
        arr[arr == nod] = np.nan
    # compute min/max ignoring nans
    mn = np.nanmin(arr)
    mx = np.nanmax(arr)
    return float(mn), float(mx)


def compute_area_per_threshold(raster_path, thresholds, mode="ABOVE"):
    """
    thresholds: iterable of numeric thresholds
    mode: "ABOVE" or "BELOW"
    returns: list of areas (same order as thresholds) in raster units^2
    """
    if gdal is None:
        raise ImportError('GDAL Python bindings are required (osgeo)')
    ds = gdal.Open(raster_path)
    if ds is None:
        raise IOError("Cannot open raster %s" % raster_path)
    band = ds.GetRasterBand(1)
    arr = band.ReadAsArray().astype(float)
    nod = band.GetNoDataValue()
    if nod is not None:
        mask = (arr == nod)
        arr = np.where(mask, np.nan, arr)
    # transform for pixel size
    gt = ds.GetGeoTransform()
    pixel_width = gt[1]
    pixel_height = abs(gt[5])
    pixel_area = abs(pixel_width * pixel_height)

    areas = []
    for thr in thresholds:
        if mode == "ABOVE":
            count = np.nansum(arr >= thr)
        else:
            count = np.nansum(arr <= thr)
        area = int(round(float(count) * pixel_area))
        areas.append(area)
    return areas


def create_contour_shapefile(raster_path, shp_path, levels):
    """Create contour lines at fixed levels using GDAL ContourGenerate.
    levels: list of numeric elevations
    """
    if gdal is None or ogr is None or osr is None:
        raise ImportError('GDAL/OGR Python bindings are required (osgeo)')
    ds = gdal.Open(raster_path)
    if ds is None:
        raise IOError("Cannot open raster %s" % raster_path)
    band = ds.GetRasterBand(1)

    # create shapefile
    drv = ogr.GetDriverByName("ESRI Shapefile")
    if os.path.exists(shp_path):
        drv.DeleteDataSource(shp_path)
    ds_shp = drv.CreateDataSource(shp_path)
    srs = osr.SpatialReference()
    proj = ds.GetProjection()
    if proj:
        srs.ImportFromWkt(proj)
    else:
        srs.ImportFromEPSG(4326)
    layer = ds_shp.CreateLayer(os.path.splitext(os.path.basename(shp_path))[0], srs, ogr.wkbLineString)
    # fields
    field_defn = ogr.FieldDefn('ELEV', ogr.OFTReal)
    layer.CreateField(field_defn)

    # GDAL ContourGenerate expects a list of fixed levels as floats
    fixed_levels = [float(l) for l in levels]

    # perform contour generation
    gdal.ContourGenerate(band, 0.0, 0.0, fixed_levels, 0, band.GetNoDataValue(), layer, -1, 0)
    ds_shp = None
    return shp_path
