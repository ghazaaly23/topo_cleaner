"""Topology cleaning engine - field independent.

Same logic as the PostGIS "topo" trigger, applied to the features you choose:
    buff   = ST_Buffer(geom, BUFFER)
    ref    = ST_UnaryUnion(ST_Collect(neighbours that intersect buff))
    geom   = ST_Snap(geom, ref, TOLERANCE)
    geom   = ST_CollectionExtract(ST_MakeValid(geom), <layer type>)
Features: dry-run preview, geometry-only updates, change limit, result verification.
"""
import csv
import os
import time

from qgis.core import (
    QgsFeature, QgsFeatureRequest, QgsGeometry, QgsPointXY, QgsProject,
    QgsVectorLayer, QgsWkbTypes,
)

from .compat import LINE, POINT, POLYGON, attr_path, text_field
from .snapcore import snap_ring

BUFFER_SEGMENTS = 8  # same default as ST_Buffer

# Defaults a fresh install opens with, in CRS units (metres on a projected
# layer). They are sized for ordinary digitising slivers: a 0.5 m snap radius
# closes boundaries drawn up to about 0.35 m apart and leaves anything wider
# alone, and the 1.0 m neighbour buffer finds those neighbours with margin.
# The dialog shows these values and can reset back to them.
DEFAULT_BUFFER = 1.0
DEFAULT_TOLERANCE = 0.5
DEFAULT_MAX_CHANGE_PCT = 5.0


class Params:
    def __init__(self, buffer=DEFAULT_BUFFER, tolerance=DEFAULT_TOLERANCE,
                 max_change_pct=DEFAULT_MAX_CHANGE_PCT, mode="all"):
        self.buffer = buffer
        self.tolerance = tolerance
        self.max_change_pct = max_change_pct
        self.mode = mode  # selected | all


# ------------------------------------------------------------------ geometry
def _pts(coords):
    return [QgsPointXY(x, y) for x, y in coords]


def _xy(points):
    return [(p.x(), p.y()) for p in points]


def snap_geometry(geom, ref_geom, tol):
    ref = list(dict.fromkeys((v.x(), v.y()) for v in ref_geom.vertices()))
    multi = geom.isMultipart()
    t = geom.type()
    if t == POLYGON:
        polys = geom.asMultiPolygon() if multi else [geom.asPolygon()]
        out = [[_pts(snap_ring(_xy(r), ref, tol)) for r in poly] for poly in polys]
        return QgsGeometry.fromMultiPolygonXY(out) if multi else QgsGeometry.fromPolygonXY(out[0])
    if t == LINE:
        lines = geom.asMultiPolyline() if multi else [geom.asPolyline()]
        out = [_pts(snap_ring(_xy(l), ref, tol)) for l in lines]
        return QgsGeometry.fromMultiPolylineXY(out) if multi else QgsGeometry.fromPolylineXY(out[0])
    if t == POINT:
        pts = geom.asMultiPoint() if multi else [geom.asPoint()]
        out = []
        for p in pts:
            best, bd = (p.x(), p.y()), tol * tol
            for (rx, ry) in ref:
                d = (rx - p.x()) ** 2 + (ry - p.y()) ** 2
                if 0 < d < bd:
                    bd, best = d, (rx, ry)
            out.append(QgsPointXY(*best))
        return QgsGeometry.fromMultiPointXY(out) if multi else QgsGeometry.fromPointXY(out[0])
    return geom


def extract_type(geom, gtype):
    """ST_CollectionExtract(geom, type)."""
    if geom is None or geom.isNull() or geom.isEmpty():
        return None
    if geom.type() == gtype:
        return geom
    parts = []
    for p in geom.asGeometryCollection():
        if p.type() == gtype:
            parts.extend(p.asGeometryCollection() if p.isMultipart() else [p])
    return QgsGeometry.collectGeometry(parts) if parts else None


def match_layer_multiplicity(geom, layer):
    layer_multi = QgsWkbTypes.isMultiType(layer.wkbType())
    if layer_multi and not geom.isMultipart():
        geom.convertToMultiType()
    elif not layer_multi and geom.isMultipart():
        if len(geom.asGeometryCollection()) == 1:
            geom.convertToSingleType()
    return geom


def vertex_count(geom):
    return sum(1 for _ in geom.vertices())


def measure(geom, gtype):
    if gtype == POLYGON:
        return geom.area()
    if gtype == LINE:
        return geom.length()
    return 0.0


# ------------------------------------------------------------------ features
def feature_label(feat):
    names = feat.fields().names()
    for name in ("id", "ID", "fid", "gid", "objectid"):
        if name in names and feat[name] not in (None, ""):
            return str(feat[name])
    return str(feat.id())


def collect_features(layer, p):
    if p.mode == "selected":
        return list(layer.selectedFeatures())
    return list(layer.getFeatures())


def compute(layer, p, progress=None):
    """Dry-run: returns result dicts. Nothing is modified."""
    gtype = layer.geometryType()
    feats = collect_features(layer, p)
    items, updated = [], {}
    total = len(feats)
    for n, feat in enumerate(feats, 1):
        if progress and not progress(n, total):
            break
        fid = feat.id()
        item = dict(fid=fid, label=feature_label(feat), status="SKIPPED", note="",
                    v_before=0, v_after=0, change_pct=0.0, new_geom=None, apply_geom=False)
        items.append(item)

        geom = updated.get(fid) or feat.geometry()
        if geom is None or geom.isNull() or geom.isEmpty():
            item["note"] = "no geometry"
            continue
        item["v_before"] = vertex_count(geom)

        try:
            buff = geom.buffer(p.buffer, BUFFER_SEGMENTS)
            neigh = []
            req = QgsFeatureRequest().setFilterRect(buff.boundingBox())
            for f in layer.getFeatures(req):
                if f.id() == fid:
                    continue
                g = updated.get(f.id()) or f.geometry()
                if g is not None and not g.isNull() and g.intersects(buff):
                    neigh.append(g)

            snapped = geom
            if neigh:
                try:
                    ref = QgsGeometry.unaryUnion(neigh)
                except Exception:
                    ref = None
                if ref is None or ref.isNull() or ref.isEmpty():
                    ref = QgsGeometry.collectGeometry(neigh)
                snapped = snap_geometry(geom, ref, p.tolerance)

            fixed = snapped if snapped.isGeosValid() else snapped.makeValid()
            result = extract_type(fixed, gtype)
        except Exception as e:  # one bad feature never stops the run
            item["note"] = f"error: {e}"
            continue

        if result is None:
            item["note"] = "empty result - original kept"
            continue
        result = match_layer_multiplicity(result, layer)
        if result.isMultipart() != QgsWkbTypes.isMultiType(layer.wkbType()):
            item["note"] = "result is multipart but layer is single-part - original kept"
            continue
        old = measure(geom, gtype)
        pct = abs(measure(result, gtype) - old) / old * 100.0 if old else 0.0
        item["change_pct"] = pct
        item["v_after"] = vertex_count(result)
        if pct > p.max_change_pct:
            item["note"] = f"size change {pct:.2f}% > limit - original kept"
            continue
        if not result.isGeosValid():
            item["note"] = "result still invalid - original kept"
            continue

        changed = result.asWkb() != geom.asWkb()
        item["new_geom"] = result
        item["apply_geom"] = changed
        item["status"] = "CHANGE" if changed else "NO_CHANGE"
        if changed:
            updated[fid] = result
        else:
            item["note"] = "already clean"
    return items


def actionable(items):
    return [i for i in items if i["apply_geom"]]


# ------------------------------------------------------------------ output
def _memory_clone(layer, name, extra_orig_fid=False):
    uri = f"{QgsWkbTypes.displayString(layer.wkbType())}?crs={layer.crs().authid()}"
    mem = QgsVectorLayer(uri, name, "memory")
    fields = layer.fields().toList()
    if extra_orig_fid:
        fields.append(text_field("orig_fid"))
    mem.dataProvider().addAttributes(fields)
    mem.updateFields()
    return mem


def _save_gpkg(mem, path):
    import processing
    processing.run("native:savefeatures", {"INPUT": mem, "OUTPUT": path})
    if not os.path.exists(path):
        raise RuntimeError(f"File was not created: {path}")


def _safe_name(layer):
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in layer.name())


def _build_backup_layer(layer, ids, with_attrs):
    """Memory layer holding the original geometries (+ attributes if with_attrs)."""
    uri = f"{QgsWkbTypes.displayString(layer.wkbType())}?crs={layer.crs().authid()}"
    mem = QgsVectorLayer(uri, "backup", "memory")
    fields = []
    if with_attrs:
        # a field called "fid" collides with the GeoPackage primary key -> skip it
        fields = [f for f in layer.fields().toList() if f.name().lower() != "fid"]
    keep_idx = [layer.fields().indexOf(f.name()) for f in fields]
    fields.append(text_field("orig_fid"))
    mem.dataProvider().addAttributes(fields)
    mem.updateFields()
    new = []
    for f in layer.getFeatures(QgsFeatureRequest().setFilterFids(ids)):
        nf = QgsFeature(mem.fields())
        nf.setGeometry(f.geometry())
        attrs = f.attributes()
        nf.setAttributes([attrs[i] for i in keep_idx] + [str(f.id())])
        new.append(nf)
    if len(new) != len(ids):
        raise RuntimeError(f"Backup read {len(new)} of {len(ids)} features - aborting.")
    ok, _ = mem.dataProvider().addFeatures(new)
    mem.updateExtents()
    if not ok or mem.featureCount() != len(ids):
        raise RuntimeError(
            f"Backup memory layer accepted {mem.featureCount()} of {len(ids)} features "
            f"(with_attrs={with_attrs}).")
    return mem


def _writer_ok_code():
    """Success code of QgsVectorFileWriter.writeAsVectorFormatV3.

    QGIS 3 spells it QgsVectorFileWriter.NoError; QGIS 4 moved it into an enum.
    Look each up by name so neither build fails at import or at write time.
    """
    from qgis.core import Qgis, QgsVectorFileWriter

    for value in (getattr(QgsVectorFileWriter, "NoError", None),
                  attr_path(Qgis, "FileWriterError.NoError"),
                  attr_path(Qgis, "VectorFileWriterResult.NoError")):
        if value is not None:
            return value
    return 0


def _write_backup_file(mem, path):
    from qgis.core import QgsVectorFileWriter, QgsCoordinateTransformContext
    opts = QgsVectorFileWriter.SaveVectorOptions()
    opts.driverName = "GPKG"
    opts.fileEncoding = "UTF-8"
    res = QgsVectorFileWriter.writeAsVectorFormatV3(
        mem, path, QgsCoordinateTransformContext(), opts)
    code, msg = res[0], res[1]
    if code != _writer_ok_code():
        raise RuntimeError(f"Backup write failed (code {code}): {msg}")
    if not os.path.exists(path):
        raise RuntimeError(f"File was not created: {path}")


def _count_backup(path):
    check = QgsVectorLayer(path, "check", "ogr")
    if not check.isValid():
        return -1, "layer could not be opened"
    n = sum(1 for _ in check.getFeatures())
    return n, ""


def make_backup(layer, items, folder):
    os.makedirs(folder, exist_ok=True)
    ids = [i["fid"] for i in actionable(items)]
    stamp = time.strftime('%Y%m%d_%H%M%S')
    problems = []
    for with_attrs in (True, False):  # fall back to geometry-only if attributes break it
        path = os.path.join(
            folder, f"{_safe_name(layer)}_backup_{stamp}{'' if with_attrs else '_geomonly'}.gpkg")
        try:
            mem = _build_backup_layer(layer, ids, with_attrs)
            _write_backup_file(mem, path)
            n, why = _count_backup(path)
        except Exception as e:
            problems.append(f"[attrs={with_attrs}] {e}")
            continue
        if n == len(ids):
            return path, len(ids)
        problems.append(f"[attrs={with_attrs}] expected {len(ids)} features, "
                        f"read back {n} {why}".strip())
    raise RuntimeError("Backup verification failed - aborting, nothing was changed.\n"
                       + "\n".join(problems))


def write_copy(layer, items, folder):
    """Writes a full corrected copy; the source is not touched."""
    os.makedirs(folder, exist_ok=True)
    by_fid = {i["fid"]: i for i in actionable(items)}
    mem = _memory_clone(layer, "copy")
    feats = []
    for f in layer.getFeatures():
        nf = QgsFeature(mem.fields())
        it = by_fid.get(f.id())
        nf.setGeometry(it["new_geom"] if it else f.geometry())
        nf.setAttributes(list(f.attributes()))
        feats.append(nf)
    mem.dataProvider().addFeatures(feats)
    path = os.path.join(folder, f"{_safe_name(layer)}_topo_cleaned_{time.strftime('%Y%m%d_%H%M%S')}.gpkg")
    _save_gpkg(mem, path)
    out = QgsVectorLayer(path, f"{layer.name()}_topo_cleaned", "ogr")
    if not out.isValid() or out.featureCount() != len(feats):
        raise RuntimeError("Copy verification failed.")
    QgsProject.instance().addMapLayer(out)
    return path, len(by_fid)


def apply_in_place(layer, items, commit):
    """Geometry updates only. NEVER deletes anything, never touches attributes."""
    before = layer.featureCount()
    if not layer.isEditable() and not layer.startEditing():
        raise RuntimeError("Could not start editing this layer.")
    done = 0
    try:
        for it in actionable(items):
            if not layer.changeGeometry(it["fid"], it["new_geom"]):
                raise RuntimeError(f"changeGeometry failed for {it['label']}")
            done += 1
        if layer.featureCount() != before:
            raise RuntimeError("Feature count changed - rolled back.")
    except Exception:
        layer.rollBack()
        raise
    if commit:
        if not layer.commitChanges():
            raise RuntimeError("Commit failed (edits are still in the edit buffer): "
                               + "; ".join(layer.commitErrors()))
        if layer.featureCount() != before:
            raise RuntimeError("Feature count differs after commit - check the data!")
        return done, True
    return done, False


def export_csv(items, path):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "fid", "status", "vertices_before", "vertices_after",
                    "size_change_pct", "note"])
        for i in items:
            w.writerow([i["label"], i["fid"], i["status"], i["v_before"], i["v_after"],
                        f"{i['change_pct']:.4f}", i["note"]])
