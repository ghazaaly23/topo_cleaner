"""Qt5 / Qt6 and QGIS 3 / 4 compatibility helpers."""
from qgis.PyQt.QtCore import Qt
from qgis.core import Qgis, QgsField, QgsWkbTypes


def qenum(cls, scope, name):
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
    try:
        from qgis.PyQt.QtCore import QMetaType
        return QgsField(name, QMetaType.Type.QString)
    except Exception:
        from qgis.PyQt.QtCore import QVariant
        return QgsField(name, QVariant.String)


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
