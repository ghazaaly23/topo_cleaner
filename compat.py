"""Qt5 / Qt6 and QGIS 3 / 4 compatibility helpers.

Enum members are looked up by name, never by attribute access, because the
flat spellings used before QGIS 4 were removed in it: QgsWkbTypes.PolygonGeometry,
QgsVectorDataProvider.ChangeGeometries, QVariant.String, QFont.DemiBold and
QgsVectorFileWriter.NoError. A dotted lookup that finds nothing returns None
instead of raising, so this one file loads on both builds.
"""
from qgis.PyQt.QtCore import Qt
from qgis.core import Qgis, QgsField, QgsWkbTypes


def attr_path(obj, path):
    """Return a dotted attribute path on ``obj``, or None if any step is missing."""
    cur = obj
    for part in path.split("."):
        cur = getattr(cur, part, None)
        if cur is None:
            return None
    return cur


def qenum(cls, scope, name):
    """Return a scoped enum member on Qt6, or the flat one on Qt5."""
    value = getattr(cls, name, None)
    if value is not None:
        return value
    return getattr(getattr(cls, scope), name)


def _first(*values):
    for value in values:
        if value is not None:
            return value
    raise AttributeError("none of the expected enum members exists in this build")


POLYGON = _first(attr_path(Qgis, "GeometryType.Polygon"),
                 attr_path(QgsWkbTypes, "PolygonGeometry"))
LINE = _first(attr_path(Qgis, "GeometryType.Line"),
              attr_path(QgsWkbTypes, "LineGeometry"))
POINT = _first(attr_path(Qgis, "GeometryType.Point"),
               attr_path(QgsWkbTypes, "PointGeometry"))


def text_field(name):
    """A text QgsField, on Qt6 (QMetaType) and Qt5 (QVariant)."""
    try:
        from qgis.PyQt.QtCore import QMetaType
    except ImportError:  # Qt5 has no QMetaType
        QMetaType = None
    qstring = attr_path(QMetaType, "Type.QString") if QMetaType is not None else None
    if qstring is not None:
        return QgsField(name, qstring)
    from qgis.PyQt.QtCore import QVariant

    legacy = getattr(QVariant, "String", None)
    if legacy is None:
        raise RuntimeError("no text field type available in this Qt build")
    return QgsField(name, legacy)


def can_change_geometries(layer):
    """True when the layer's provider can change geometries in place."""
    try:
        from qgis.core import QgsVectorDataProvider

        flag = getattr(QgsVectorDataProvider, "ChangeGeometries", None)
        if flag is None:
            flag = attr_path(Qgis, "VectorProviderCapability.ChangeGeometries")
        if flag is None:
            return False
        return bool(layer.dataProvider().capabilities() & flag)
    except Exception:
        return False
