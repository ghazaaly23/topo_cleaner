"""Qt5 / Qt6 and QGIS 3.10 -> 4.x compatibility helpers."""
from qgis.PyQt.QtCore import Qt
from qgis.core import Qgis, QgsField, QgsWkbTypes


def qenum(cls, scope, name):
    """Qt5 style (Qt.UserRole) first, Qt6 scoped style (Qt.ItemDataRole.UserRole) second."""
    try:
        return getattr(cls, name)
    except AttributeError:
        return getattr(getattr(cls, scope), name)


try:
    POLYGON = Qgis.GeometryType.Polygon
    LINE = Qgis.GeometryType.Line
    POINT = Qgis.GeometryType.Point
except AttributeError:
    POLYGON = QgsWkbTypes.PolygonGeometry
    LINE = QgsWkbTypes.LineGeometry
    POINT = QgsWkbTypes.PointGeometry


def text_field(name):
    """A string field for any QGIS version (QVariant on 3.x, QMetaType on 4.x)."""
    try:
        from qgis.PyQt.QtCore import QVariant
        return QgsField(name, QVariant.String)
    except Exception:
        from qgis.PyQt.QtCore import QMetaType
        return QgsField(name, QMetaType.Type.QString)


def wkb_name(wkb):
    try:
        return QgsWkbTypes.displayString(wkb)
    except Exception:
        return str(getattr(wkb, "name", wkb))


def is_multi(wkb):
    try:
        return bool(QgsWkbTypes.isMultiType(wkb))
    except Exception:
        return wkb_name(wkb).startswith("Multi")


def can_change_geometries(layer):
    try:
        from qgis.core import QgsVectorDataProvider
        try:
            flag = QgsVectorDataProvider.ChangeGeometries
        except AttributeError:
            flag = Qgis.VectorProviderCapability.ChangeGeometries
        return bool(layer.dataProvider().capabilities() & flag)
    except Exception:
        return False


def _writer_ok(code):
    from qgis.core import QgsVectorFileWriter
    try:
        ok = QgsVectorFileWriter.NoError
    except AttributeError:
        ok = QgsVectorFileWriter.WriterError.NoError
    return code == ok


def write_vector_file(layer, path, driver="GPKG"):
    """Write `layer` to `path` on every QGIS version. Raises RuntimeError on failure.

    Uses writeAsVectorFormatV3 (3.20+, 4.x), then V2 (3.10+), then the old API.
    """
    from qgis.core import QgsCoordinateTransformContext, QgsVectorFileWriter
    opts = QgsVectorFileWriter.SaveVectorOptions()
    opts.driverName = driver
    opts.fileEncoding = "UTF-8"
    res = None
    for fn_name in ("writeAsVectorFormatV3", "writeAsVectorFormatV2"):
        fn = getattr(QgsVectorFileWriter, fn_name, None)
        if fn is not None:
            res = fn(layer, path, QgsCoordinateTransformContext(), opts)
            break
    if res is None:
        res = QgsVectorFileWriter.writeAsVectorFormat(layer, path, "UTF-8", layer.crs(), driver)
    if isinstance(res, (tuple, list)):
        code = res[0]
        msg = res[1] if len(res) > 1 else ""
    else:
        code, msg = res, ""
    if not _writer_ok(code):
        raise RuntimeError(f"Write failed (code {code}): {msg}")
