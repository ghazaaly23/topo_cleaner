import os

from qgis.PyQt.QtCore import QSettings, Qt
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import (
    QAbstractItemView, QApplication, QCheckBox, QComboBox, QDialog,
    QDoubleSpinBox, QFileDialog, QFormLayout, QFrame, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QMessageBox, QProgressBar, QPushButton, QRadioButton,
    QScrollArea, QSizePolicy, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
from qgis.core import QgsMessageLog, QgsProject, QgsVectorLayer

from . import engine, ui_style
from .compat import LINE, POINT, POLYGON, can_change_geometries, qenum

ROLE = qenum(Qt, "ItemDataRole", "UserRole")
NO_EDIT = qenum(QAbstractItemView, "EditTrigger", "NoEditTriggers")
SEL_ROWS = qenum(QAbstractItemView, "SelectionBehavior", "SelectRows")
SEL_SINGLE = qenum(QAbstractItemView, "SelectionMode", "SingleSelection")
STRETCH = qenum(QHeaderView, "ResizeMode", "Stretch")
FIXED = qenum(QHeaderView, "ResizeMode", "Fixed")
TO_CONTENTS = qenum(QHeaderView, "ResizeMode", "ResizeToContents")
YES = qenum(QMessageBox, "StandardButton", "Yes")
NO = qenum(QMessageBox, "StandardButton", "No")
ALIGN_CENTER = qenum(Qt, "AlignmentFlag", "AlignCenter")
ALIGN_RIGHT = qenum(Qt, "AlignmentFlag", "AlignRight")
ALIGN_VCENTER = qenum(Qt, "AlignmentFlag", "AlignVCenter")
WRAP_ALL = qenum(QFormLayout, "RowWrapPolicy", "WrapAllRows")
GROW_ALL = qenum(QFormLayout, "FieldGrowthPolicy", "AllNonFixedFieldsGrow")
NO_FRAME = qenum(QFrame, "Shape", "NoFrame")
HAND = qenum(Qt, "CursorShape", "PointingHandCursor")
TIP_ROLE = qenum(Qt, "ItemDataRole", "ToolTipRole")
BACK_ROLE = qenum(Qt, "ItemDataRole", "BackgroundRole")

AUTHOR = "Mustafa Elghazaly"
VERSION = "1.3.2"

LABELS = {"CHANGE": "Will change", "NO_CHANGE": "No change", "SKIPPED": "Skipped"}

SETTINGS_ORG = "TopoCleaner"
SETTINGS_APP = "TopoCleaner"
THEME_KEY = "ui/theme"


def load_theme():
    """Return the remembered theme key, or the default when none is usable."""
    try:
        key = QSettings(SETTINGS_ORG, SETTINGS_APP).value(THEME_KEY, ui_style.DEFAULT_THEME)
    except Exception:
        return ui_style.DEFAULT_THEME
    key = str(key or ui_style.DEFAULT_THEME)
    return key if ui_style.is_valid(key) else ui_style.DEFAULT_THEME


def save_theme(key):
    """Remember the chosen theme between sessions."""
    try:
        settings = QSettings(SETTINGS_ORG, SETTINGS_APP)
        settings.setValue(THEME_KEY, key)
        settings.sync()
    except Exception:
        QgsMessageLog.logMessage("Could not save the theme setting", "Topo Cleaner")


class CleanerDialog(QDialog):
    def __init__(self, iface):
        super().__init__(iface.mainWindow())
        self.iface = iface
        self.setObjectName("TopoDlg")
        self.setWindowTitle(f"Topo Cleaner  ·  by {AUTHOR}")
        icon_path = os.path.join(os.path.dirname(__file__), "icon.svg")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        self.resize(1180, 820)
        self.setMinimumSize(980, 640)
        self.theme = load_theme()
        ui_style.set_theme(self.theme)
        self.setStyleSheet(ui_style.stylesheet())
        self.items, self.cancel, self.preview_layer = [], False, None
        self._row_status = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ------------------------------------------------------------ header
        root.addWidget(self._build_header())

        # ------------------------------------------------------------- body
        body = QHBoxLayout()
        body.setContentsMargins(20, 18, 20, 14)
        body.setSpacing(18)
        root.addLayout(body, 1)

        # left pane (settings)
        left = QWidget()
        left.setObjectName("leftPane")
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 6, 0)
        lv.setSpacing(14)

        c1, f1 = self._card(1, "Layer")
        self.layer_cb = QComboBox()
        self.layer_cb.setSizeAdjustPolicy(qenum(QComboBox, "SizeAdjustPolicy", "AdjustToMinimumContentsLengthWithIcon"))
        self.layer_cb.setMinimumContentsLength(12)
        f1.addRow(self._lbl("Layer"), self.layer_cb)
        row = QHBoxLayout()
        row.setSpacing(16)
        self.r_all = QRadioButton("All features")
        self.r_sel = QRadioButton("Selected only")
        row.addWidget(self.r_all)
        row.addWidget(self.r_sel)
        row.addStretch()
        f1.addRow(self._lbl("Scope"), row)
        self.src_info = QLabel("")
        self.src_info.setObjectName("hint")
        self.src_info.setWordWrap(True)
        f1.addRow(self.src_info)
        lv.addWidget(c1)

        c2, f2 = self._card(2, "Parameters", ("Reset to defaults", self.reset_defaults))
        self.sp_buf = self._spin(engine.DEFAULT_BUFFER, 6)
        self.sp_tol = self._spin(engine.DEFAULT_TOLERANCE, 6)
        self.sp_chg = self._spin(engine.DEFAULT_MAX_CHANGE_PCT, 2, 0.0, 100.0)
        self.sp_buf.setToolTip("Default %g. Every feature within this distance is "
                               "treated as a neighbour." % engine.DEFAULT_BUFFER)
        self.sp_tol.setToolTip("Default %g. How far a vertex may move to land on a "
                               "neighbour's vertex." % engine.DEFAULT_TOLERANCE)
        self.sp_chg.setToolTip("Default %g%%. A feature whose area or length would change "
                               "more than this is left alone." % engine.DEFAULT_MAX_CHANGE_PCT)
        f2.addRow(self._lbl("Neighbour buffer (CRS units)"), self.sp_buf)
        f2.addRow(self._lbl("Snap tolerance (CRS units)"), self.sp_tol)
        f2.addRow(self._lbl("Max change per feature (%)"), self.sp_chg)
        self.crs_lbl = QLabel("")
        self.crs_lbl.setObjectName("hint")
        self.crs_lbl.setWordWrap(True)
        f2.addRow(self.crs_lbl)
        lv.addWidget(c2)

        c3, f3 = self._card(3, "Output")
        brow = QHBoxLayout()
        brow.setSpacing(8)
        self.backup_dir = QLineEdit(os.path.join(os.path.expanduser("~"), "topo_cleaner_output"))
        bb = QPushButton("Browse…")
        bb.setCursor(HAND)
        bb.clicked.connect(self.browse_backup)
        brow.addWidget(self.backup_dir, 1)
        brow.addWidget(bb)
        f3.addRow(self._lbl("Output folder"), brow)
        self.chk_copy = QCheckBox("Write a cleaned copy (GeoPackage)")
        self.chk_commit = QCheckBox("Save edits to the source automatically")
        f3.addRow(self.chk_copy)
        f3.addRow(self.chk_commit)
        lv.addWidget(c3)
        lv.addStretch()

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(NO_FRAME)
        scroll.setWidget(left)
        scroll.setHorizontalScrollBarPolicy(qenum(Qt, "ScrollBarPolicy", "ScrollBarAlwaysOff"))
        scroll.setFixedWidth(420)
        body.addWidget(scroll)

        # right pane (actions + results)
        right = QVBoxLayout()
        right.setSpacing(12)
        body.addLayout(right, 1)

        arow = QHBoxLayout()
        arow.setSpacing(10)
        self.btn_prev = QPushButton("Preview")
        self.btn_prev.setObjectName("accent")
        self.btn_apply = QPushButton("Apply changes")
        self.btn_apply.setObjectName("primary")
        self.btn_apply.setEnabled(False)
        self.btn_cancel = QPushButton("Stop")
        self.btn_cancel.setObjectName("danger")
        self.btn_cancel.setEnabled(False)
        for b in (self.btn_prev, self.btn_apply, self.btn_cancel):
            b.setMinimumHeight(38)
            b.setCursor(HAND)
        arow.addWidget(self.btn_prev, 2)
        arow.addWidget(self.btn_apply, 2)
        arow.addWidget(self.btn_cancel, 1)
        right.addLayout(arow)

        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setVisible(False)
        right.addWidget(self.bar)

        srow = QHBoxLayout()
        srow.setSpacing(10)
        self.st_total, w1 = self._stat("FEATURES", "statVal")
        self.st_change, w2 = self._stat("WILL CHANGE", "statValChange")
        self.st_clean, w3 = self._stat("ALREADY CLEAN", "statValClean")
        self.st_skip, w4 = self._stat("SKIPPED", "statValSkip")
        for w in (w1, w2, w3, w4):
            srow.addWidget(w, 1)
        right.addLayout(srow)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "STATUS", "VERTICES", "CHANGE %", "NOTE"])
        self.table.setEditTriggers(NO_EDIT)
        self.table.setSelectionBehavior(SEL_ROWS)
        self.table.setSelectionMode(SEL_SINGLE)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(34)
        hh = self.table.horizontalHeader()
        hh.setHighlightSections(False)
        for c in (0, 2, 3):
            hh.setSectionResizeMode(c, TO_CONTENTS)
        hh.setSectionResizeMode(1, FIXED)
        hh.setSectionResizeMode(4, STRETCH)
        right.addWidget(self.table, 1)

        self.status = QLabel("Select a layer, then run Preview to review the proposed changes.")
        self.status.setObjectName("status")
        self.status.setWordWrap(True)
        right.addWidget(self.status)

        # ------------------------------------------------------------ footer
        foot = QFrame()
        foot.setObjectName("footer")
        fl = QHBoxLayout(foot)
        fl.setContentsMargins(20, 10, 20, 10)
        fl.setSpacing(6)
        t1 = QLabel("Topo Cleaner")
        t1.setObjectName("footText")
        t2 = QLabel("·")
        t2.setObjectName("footText")
        t3 = QLabel("Author:")
        t3.setObjectName("footText")
        t4 = QLabel(AUTHOR)
        t4.setObjectName("footAuthor")
        for w in (t1, t2, t3, t4):
            fl.addWidget(w)
        fl.addStretch()
        self.btn_csv = QPushButton("Export report…")
        self.btn_csv.setObjectName("flat")
        self.btn_close = QPushButton("Close")
        for b in (self.btn_csv, self.btn_close):
            b.setCursor(HAND)
        fl.addWidget(self.btn_csv)
        fl.addWidget(self.btn_close)
        root.addWidget(foot)

        # ------------------------------------------------------------- logic
        ok = (POLYGON, LINE, POINT)
        self.layers = [l for l in QgsProject.instance().mapLayers().values()
                       if isinstance(l, QgsVectorLayer) and l.isValid() and l.geometryType() in ok]
        for l in self.layers:
            self.layer_cb.addItem(f"{l.name()}   [{l.providerType()}]")
        if not self.layers:
            self.status.setText("No vector layers in the project. Load one first.")
            self.btn_prev.setEnabled(False)
        self.layer_cb.currentIndexChanged.connect(self.layer_changed)
        self.btn_prev.clicked.connect(self.preview)
        self.btn_apply.clicked.connect(self.apply)
        self.btn_cancel.clicked.connect(self.stop)
        self.btn_csv.clicked.connect(self.export)
        self.btn_close.clicked.connect(self.close)
        self.table.itemSelectionChanged.connect(self.zoom_to_row)
        for w in (self.sp_buf, self.sp_tol, self.sp_chg):
            w.valueChanged.connect(self.invalidate)
        for w in (self.r_all, self.r_sel):
            w.toggled.connect(self.invalidate)
        self.layer_changed()

    # ----------------------------------------------------------------- theme
    def _select_theme(self, key):
        index = self.theme_cb.findData(key)
        if index >= 0 and index != self.theme_cb.currentIndex():
            self.theme_cb.blockSignals(True)
            self.theme_cb.setCurrentIndex(index)
            self.theme_cb.blockSignals(False)

    def theme_changed(self, index):
        key = str(self.theme_cb.currentData() or ui_style.DEFAULT_THEME)
        if not ui_style.is_valid(key) or key == ui_style.current_key():
            return
        ui_style.set_theme(key)
        save_theme(key)
        self.apply_theme()
        self.status.setText(f"Theme: {ui_style.theme_label(key)}.")

    def apply_theme(self):
        """Re-apply the active theme to the dialog, the badges and the table."""
        self.setStyleSheet(ui_style.stylesheet())
        self._repolish_crs()
        self._recolor_table()
        self.update()

    def _repolish_crs(self):
        l = self.layer()
        geo = False
        if l is not None:
            try:
                geo = l.crs().isGeographic()
            except Exception:
                geo = False
        self.crs_lbl.setObjectName("warn" if geo else "hint")
        self.crs_lbl.setStyleSheet("")
        self.crs_lbl.style().unpolish(self.crs_lbl)
        self.crs_lbl.style().polish(self.crs_lbl)

    def _recolor_table(self):
        ink = ui_style.qcolor("text")
        for r in range(self.table.rowCount()):
            for c in range(self.table.columnCount()):
                cell = self.table.item(r, c)
                if cell is None:
                    continue
                cell.setForeground(ink)
                cell.setData(BACK_ROLE, None)

    # ---------------------------------------------------------------- widgets
    def _build_header(self):
        h = QFrame()
        h.setObjectName("header")
        h.setFixedHeight(92)
        lay = QHBoxLayout(h)
        lay.setContentsMargins(26, 0, 26, 0)
        lay.setSpacing(14)

        logo = QLabel()
        icon_path = os.path.join(os.path.dirname(__file__), "icon.svg")
        try:
            pm = QIcon(icon_path).pixmap(46, 46)
            if not pm.isNull():
                logo.setPixmap(pm)
        except Exception:
            QgsMessageLog.logMessage("Could not load the plugin icon", "Topo Cleaner")
        logo.setFixedSize(50, 50)
        lay.addWidget(logo)

        titles = QVBoxLayout()
        titles.setSpacing(2)
        titles.addStretch()
        trow = QHBoxLayout()
        trow.setSpacing(10)
        t = QLabel("Topo Cleaner")
        t.setObjectName("appTitle")
        v = QLabel(f"v{VERSION}")
        v.setObjectName("verTag")
        trow.addWidget(t)
        trow.addWidget(v, 0, ALIGN_VCENTER)
        trow.addStretch()
        titles.addLayout(trow)
        s = QLabel("Snap to neighbours and repair geometry on any vector layer")
        s.setObjectName("appSub")
        titles.addWidget(s)
        titles.addStretch()
        lay.addLayout(titles, 1)

        theme_box = QVBoxLayout()
        theme_box.setSpacing(3)
        theme_box.addStretch()
        cap = QLabel("THEME")
        cap.setObjectName("themeCap")
        cap.setAlignment(ALIGN_RIGHT | ALIGN_VCENTER)
        self.theme_cb = QComboBox()
        self.theme_cb.setObjectName("themeCombo")
        self.theme_cb.setCursor(HAND)
        self.theme_cb.setMinimumWidth(140)
        self.theme_cb.setSizeAdjustPolicy(
            qenum(QComboBox, "SizeAdjustPolicy", "AdjustToMinimumContentsLengthWithIcon"))
        self.theme_cb.setMinimumContentsLength(8)
        for key in ui_style.theme_keys():
            self.theme_cb.addItem(ui_style.theme_label(key), key)
            self.theme_cb.setItemData(self.theme_cb.count() - 1,
                                      ui_style.theme_hint(key), TIP_ROLE)
        self.theme_cb.setToolTip("Interface theme")
        self._select_theme(self.theme)
        self.theme_cb.currentIndexChanged.connect(self.theme_changed)
        theme_box.addWidget(cap)
        theme_box.addWidget(self.theme_cb)
        theme_box.addStretch()
        lay.addLayout(theme_box)

        auth = QVBoxLayout()
        auth.setSpacing(1)
        auth.addStretch()
        cap = QLabel("AUTHOR")
        cap.setObjectName("authorCap")
        cap.setAlignment(ALIGN_RIGHT | ALIGN_VCENTER)
        name = QLabel(AUTHOR)
        name.setObjectName("authorName")
        name.setAlignment(ALIGN_RIGHT | ALIGN_VCENTER)
        auth.addWidget(cap)
        auth.addWidget(name)
        auth.addStretch()
        lay.addLayout(auth)
        return h

    def _card(self, number, title, action=None):
        frame = QFrame()
        frame.setObjectName("card")
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(8)
        head = QHBoxLayout()
        head.setSpacing(10)
        badge = QLabel(str(number))
        badge.setObjectName("badge")
        badge.setFixedSize(24, 24)
        badge.setAlignment(ALIGN_CENTER)
        t = QLabel(title)
        t.setObjectName("cardTitle")
        head.addWidget(badge)
        head.addWidget(t)
        head.addStretch()
        if action is not None:
            label, slot = action
            btn = QPushButton(label)
            btn.setObjectName("flat")
            btn.setCursor(HAND)
            btn.setToolTip("Back to the values a fresh install starts with.")
            btn.clicked.connect(slot)
            head.addWidget(btn)
        lay.addLayout(head)
        form = QFormLayout()
        form.setRowWrapPolicy(WRAP_ALL)
        form.setFieldGrowthPolicy(GROW_ALL)
        form.setVerticalSpacing(6)
        form.setHorizontalSpacing(10)
        form.setContentsMargins(0, 0, 0, 0)
        lay.addLayout(form)
        return frame, form

    @staticmethod
    def _lbl(text):
        l = QLabel(text)
        l.setObjectName("fieldLabel")
        return l

    @staticmethod
    def _stat(title, val_obj):
        f = QFrame()
        f.setObjectName("stat")
        lay = QVBoxLayout(f)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(2)
        t = QLabel(title)
        t.setObjectName("statTitle")
        v = QLabel("–")
        v.setObjectName(val_obj)
        lay.addWidget(t)
        lay.addWidget(v)
        return v, f

    @staticmethod
    def _spin(val, dec, lo=0.0, hi=1e9):
        s = QDoubleSpinBox()
        s.setDecimals(dec)
        s.setRange(lo, hi)
        s.setSingleStep(10 ** -(dec - 1) if dec > 1 else 1)
        s.setValue(val)
        return s

    def reset_defaults(self):
        """Put the three parameters back to the values a fresh install uses."""
        for spin, value in ((self.sp_buf, engine.DEFAULT_BUFFER),
                            (self.sp_tol, engine.DEFAULT_TOLERANCE),
                            (self.sp_chg, engine.DEFAULT_MAX_CHANGE_PCT)):
            spin.setValue(value)
        self.status.setText(
            "Parameters reset to defaults: neighbour buffer %g, snap tolerance %g, "
            "max change %g%%." % (engine.DEFAULT_BUFFER, engine.DEFAULT_TOLERANCE,
                                  engine.DEFAULT_MAX_CHANGE_PCT))

    def _set_stats(self, total="–", change="–", clean="–", skip="–"):
        self.st_total.setText(str(total))
        self.st_change.setText(str(change))
        self.st_clean.setText(str(clean))
        self.st_skip.setText(str(skip))

    # ------------------------------------------------------------------ logic
    def layer(self):
        i = self.layer_cb.currentIndex()
        return self.layers[i] if 0 <= i < len(self.layers) else None

    def params(self):
        return engine.Params(buffer=self.sp_buf.value(), tolerance=self.sp_tol.value(),
                             max_change_pct=self.sp_chg.value(),
                             mode="selected" if self.r_sel.isChecked() else "all")

    def invalidate(self, *_):
        self.btn_apply.setEnabled(False)
        self.items = []
        self._set_stats()

    def layer_changed(self):
        self.invalidate()
        l = self.layer()
        if not l:
            return
        nsel = l.selectedFeatureCount()
        (self.r_sel if nsel else self.r_all).setChecked(True)
        editable = can_change_geometries(l)
        self.src_info.setText(f"{l.providerType()}  ·  {l.featureCount()} features  ·  {nsel} selected  ·  "
                              f"{'editable' if editable else 'read-only (a copy will be written)'}")
        self.chk_copy.setChecked(not editable)
        self.chk_copy.setEnabled(editable)
        geo = l.crs().isGeographic()
        txt = f"CRS: {l.crs().authid()} ({'degrees' if geo else 'projected units'})."
        if geo:
            txt += (" Degrees: 0.002° is about 200 m. Use a much smaller tolerance "
                    "(e.g. 0.00000002 ≈ 2 mm).")
        self.crs_lbl.setObjectName("warn" if geo else "hint")
        self.crs_lbl.setStyleSheet("")  # re-polish with the new object name
        self.crs_lbl.style().unpolish(self.crs_lbl)
        self.crs_lbl.style().polish(self.crs_lbl)
        self.crs_lbl.setText(txt)

    def browse_backup(self):
        d = QFileDialog.getExistingDirectory(self, "Output folder", self.backup_dir.text())
        if d:
            self.backup_dir.setText(d)

    def stop(self):
        self.cancel = True

    def _progress(self, n, total):
        self.bar.setMaximum(total or 1)
        self.bar.setValue(n)
        if n % 10 == 0:
            QApplication.processEvents()
        return not self.cancel

    def preview(self):
        l = self.layer()
        if not l:
            return
        p = self.params()
        if p.mode == "selected" and not l.selectedFeatureCount():
            QMessageBox.warning(self, "Topo Cleaner", "No features are selected on this layer.")
            return
        self.cancel = False
        self.btn_prev.setEnabled(False)
        self.btn_apply.setEnabled(False)
        self.btn_cancel.setEnabled(True)
        self.bar.setVisible(True)
        self.bar.setValue(0)
        self.table.setRowCount(0)
        self._set_stats()
        self.status.setText("Working…")
        QApplication.processEvents()
        try:
            self.items = engine.compute(l, p, self._progress)
        except Exception as e:
            self.items = []
            QMessageBox.critical(self, "Topo Cleaner", f"Preview failed:\n{e}")
        self.preview_layer = l
        self.bar.setVisible(False)
        self.btn_cancel.setEnabled(False)
        self.btn_prev.setEnabled(True)
        self.fill_table()

    def fill_table(self):
        self.table.setRowCount(len(self.items))
        self._row_status = {}
        ink = ui_style.qcolor("text")
        for r, it in enumerate(self.items):
            vals = [it["label"], LABELS[it["status"]], f"{it['v_before']} → {it['v_after']}",
                    f"{it['change_pct']:.3f}", it["note"]]
            self._row_status[r] = it["status"]
            for c, v in enumerate(vals):
                if c == 1:
                    chip = QLabel(LABELS[it["status"]])
                    chip.setObjectName("statusChip")
                    chip.setProperty("tsStatus", it["status"])
                    chip.setAlignment(ALIGN_CENTER)
                    chip.setToolTip(it["status"].replace("_", " ").title())
                    self.table.setCellWidget(r, c, chip)
                    continue
                cell = QTableWidgetItem(v)
                cell.setForeground(ink)
                if c == 0:
                    cell.setData(ROLE, it["fid"])
                self.table.setItem(r, c, cell)
        chip_w = 0
        for r in range(self.table.rowCount()):
            chip = self.table.cellWidget(r, 1)
            if chip is not None:
                chip_w = max(chip_w, chip.sizeHint().width())
        self.table.setColumnWidth(1, max(chip_w + 16, 96))
        n_ch = len(engine.actionable(self.items))
        n_sk = sum(1 for i in self.items if i["status"] == "SKIPPED")
        n_cl = len(self.items) - n_ch - n_sk
        self._set_stats(len(self.items), n_ch, n_cl, n_sk)
        self.status.setText(f"{len(self.items)} feature(s) analysed: {n_ch} will change, "
                            f"{n_cl} already clean, {n_sk} skipped.")
        self.btn_apply.setEnabled(n_ch > 0)

    def zoom_to_row(self):
        rows = self.table.selectionModel().selectedRows()
        l = self.preview_layer
        if not rows or not l:
            return
        fid = self.table.item(rows[0].row(), 0).data(ROLE)
        try:
            canvas = self.iface.mapCanvas()
            canvas.zoomToFeatureIds(l, [fid])
            canvas.flashFeatureIds(l, [fid])
        except Exception:
            QgsMessageLog.logMessage("Could not zoom to the feature", "Topo Cleaner")

    def apply(self):
        l = self.preview_layer
        todo = engine.actionable(self.items)
        if not l or not todo:
            return
        copy_mode = self.chk_copy.isChecked() or not can_change_geometries(l)
        folder = self.backup_dir.text().strip()
        if copy_mode and not folder:
            QMessageBox.warning(self, "Topo Cleaner", "Choose an output folder.")
            return
        what = ("A cleaned copy will be written to the output folder." if copy_mode else
                f"The geometry of {len(todo)} feature(s) will be updated.")
        if QMessageBox.question(self, "Apply changes", what + "\n\nContinue?", YES | NO) != YES:
            return
        QApplication.setOverrideCursor(qenum(Qt, "CursorShape", "WaitCursor"))
        try:
            if copy_mode:
                path, n = engine.write_copy(l, self.items, folder)
                msg = f"Done. Cleaned copy ({n} feature(s) updated) added to the project:\n{path}"
            else:
                done, committed = engine.apply_in_place(l, self.items, self.chk_commit.isChecked())
                msg = f"Done. {done} feature(s) updated.\n"
                msg += ("Changes were saved to the data source." if committed else
                        "The layer is in edit mode: review the result, then save the layer edits.")
            self.status.setText(msg.replace("\n", " "))
            l.triggerRepaint()
            QApplication.restoreOverrideCursor()
            QMessageBox.information(self, "Topo Cleaner", msg)
            self.btn_apply.setEnabled(False)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            self.status.setText(f"Stopped: {e}")
            QMessageBox.critical(self, "Topo Cleaner", str(e))

    def export(self):
        if not self.items:
            QMessageBox.information(self, "Topo Cleaner", "Run Preview first.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export report", "topo_cleaner_report.csv",
                                              "CSV (*.csv)")
        if path:
            engine.export_csv(self.items, path)
            self.status.setText(f"Saved: {path}")
