import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QLabel, QHBoxLayout, 
    QTableWidget, QTableWidgetItem, QFileDialog, QInputDialog, QMessageBox, QHeaderView, QSizePolicy, QComboBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread, pyqtSlot
from PyQt6.QtGui import QPixmap, QTransform
from logic.pdf_engine import PDFEngine
from logic.translator import t

class EstimationWorker(QThread):
    """
    Worker thread to estimate compressed size without blocking the UI.
    """
    result_ready = pyqtSignal(str, object) # file path, size (int or None)

    def __init__(self, file_path, engine):
        super().__init__()
        self.file_path = file_path
        self.engine = engine
        self.level = "normal"

    def run(self):
        try:
            size = self.engine.get_compressed_size(self.file_path, self.level)
        except Exception:
            size = None
        self.result_ready.emit(self.file_path, size)

class ProcessingPage(QWidget):
    """
    Page where the actual file processing happens.
    """
    backRequested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.pdf_engine = PDFEngine()
        self.current_mode = "" # compress, convert, rename
        self.file_list = []    # List of absolute file paths in current order
        self.workers = {}      # map path -> worker (using path instead of row index now)
        self.active_workers = set() # Keep replaced workers alive until their threads stop
        self.estimated_sizes = {} # map path -> estimated size
        self.compression_levels = {} # map path -> "high" | "normal" | "low"
        self.rotations = {}    # map path -> angle
        self.thumbnails = {}   # map path -> QLabel
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30, 30, 30, 30)
        self.layout.setSpacing(20)
        
        # Dark Theme Styling
        self.setStyleSheet("""
            QWidget {
                background-color: #1e272e;
                color: #ecf0f1;
            }
            QLabel {
                color: #ecf0f1;
            }
            QTableWidget {
                background-color: #2f3640;
                color: #ecf0f1;
                border: 1px solid #7f8c8d;
                border-radius: 5px;
                gridline-color: #3d4652;
            }
            QHeaderView::section {
                background-color: #3d4652;
                color: #ecf0f1;
                padding: 5px;
                border: 1px solid #1e272e;
                font-weight: bold;
            }
            QTableWidget::item {
                padding: 10px;
            }
            QComboBox {
                background-color: #3d4652;
                color: #ecf0f1;
                border: 1px solid #7f8c8d;
                border-radius: 5px;
                padding: 5px;
                font-weight: bold;
            }
            QComboBox::drop-down {
                border: 0px;
            }
            QComboBox QAbstractItemView {
                background-color: #2f3640;
                color: #ecf0f1;
                selection-background-color: #3498db;
                border: 1px solid #7f8c8d;
            }
        """)

        # Header with Back Button
        header_layout = QHBoxLayout()
        self.btn_back = QPushButton()
        self.btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_back.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 5px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #95a5a6;
            }
        """)
        self.btn_back.clicked.connect(self.backRequested.emit)
        header_layout.addWidget(self.btn_back)
        
        self.title_label = QLabel()
        self.title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #3498db;")
        header_layout.addWidget(self.title_label, alignment=Qt.AlignmentFlag.AlignCenter)
        header_layout.addStretch()
        
        self.layout.addLayout(header_layout)

        self.limits_label = QLabel()
        self.limits_label.setWordWrap(True)
        self.limits_label.setStyleSheet(
            "font-size: 13px; color: #ecf0f1; background-color: #2f3640; "
            "border-radius: 6px; padding: 10px;"
        )
        self.layout.addWidget(self.limits_label)

        # File Table (Reorder, Preview, Filename, Orig Size, Level, Est Size, Rotation, Action)
        self.file_table = QTableWidget(0, 8)
        self.file_table.setWordWrap(True)
        self.layout.addWidget(self.file_table)

        # Controls
        self.controls_layout = QHBoxLayout()
        self.btn_add_files = QPushButton()
        self.btn_add_files.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add_files.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border-radius: 10px;
                padding: 12px 25px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)

        self.btn_action = QPushButton()
        self.btn_action.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_action.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 10px;
                padding: 12px 25px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)

        self.controls_layout.addWidget(self.btn_add_files)
        self.controls_layout.addStretch()
        self.controls_layout.addWidget(self.btn_action)
        self.layout.addLayout(self.controls_layout)

        # Connections
        self.btn_add_files.clicked.connect(self._add_files)
        self.btn_action.clicked.connect(self._run_action)
        
        self.retranslate_ui()

    def set_mode(self, mode):
        self.current_mode = mode
        self.file_list.clear()
        # Detach old requests; they finish safely in the background and their
        # results are ignored because they are no longer in self.workers.
        self.workers.clear()
        self.estimated_sizes.clear()
        self.compression_levels.clear()
        self.rotations.clear()
        self.thumbnails.clear()
        self.file_table.setRowCount(0)
        self.retranslate_ui()

    def retranslate_ui(self):
        self.btn_back.setText(t("back"))
        self.btn_add_files.setText(t("add_files"))
        
        # 0: Reorder, 1: Preview, 2: Filename, 3: Orig Size, 4: Level, 5: Est Size, 6: Rotation, 7: Action
        self.file_table.setHorizontalHeaderLabels([
            t("reorder"),
            "Img",
            t("file_path"),
            t("original_size"),
            t("compression_level"),
            t("estimated_size"),
            t("rotation"),
            t("remove")
        ])

        header = self.file_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.file_table.setColumnWidth(0, 130)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.file_table.setColumnWidth(1, 350)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.file_table.setColumnWidth(4, 150)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        self.file_table.setColumnWidth(6, 150)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)
        self.file_table.setColumnWidth(7, 150)
        
        self.file_table.verticalHeader().setDefaultSectionSize(220)
        self.file_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        if self.current_mode == "compress":
            self.title_label.setText(t("compress_pdf"))
            self.btn_action.setText(t("compress_pdf"))
            self.limits_label.setText(t("compression_limits"))
            self.file_table.setColumnHidden(0, True) # Reorder
            self.file_table.setColumnHidden(1, True) # Preview
            self.file_table.setColumnHidden(3, False) # Orig Size
            self.file_table.setColumnHidden(4, False) # Level
            self.file_table.setColumnHidden(5, False) # Est Size
            self.file_table.setColumnHidden(6, True)  # Rotation
        elif self.current_mode == "convert":
            self.title_label.setText(t("convert_images"))
            self.btn_action.setText(t("process"))
            self.limits_label.setText(t("conversion_limits"))
            self.file_table.setColumnHidden(0, False) # Reorder
            self.file_table.setColumnHidden(1, False) # Preview
            self.file_table.setColumnHidden(3, True)  # Orig Size
            self.file_table.setColumnHidden(4, True)  # Level
            self.file_table.setColumnHidden(5, True)  # Est Size
            self.file_table.setColumnHidden(6, False) # Rotation
        elif self.current_mode == "rename":
            self.title_label.setText(t("rename_files"))
            self.btn_action.setText(t("process"))
            self.limits_label.setText(t("rename_limits"))
            self.file_table.setColumnHidden(0, True)
            self.file_table.setColumnHidden(1, True)
            self.file_table.setColumnHidden(3, True)
            self.file_table.setColumnHidden(4, True)
            self.file_table.setColumnHidden(5, True)
            self.file_table.setColumnHidden(6, True)
        else:
            self.title_label.setText(t("app_title"))
            self.btn_action.setText(t("process"))
            self.limits_label.setText(t("general_limits"))

    def _format_size(self, size_bytes):
        if size_bytes is None: return t("calculating")
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"

    def _add_files(self):
        filter_str = f"{t('all_files')} (*.*)"
        if self.current_mode == "compress":
            filter_str = f"{t('pdf_files')} (*.pdf)"
        elif self.current_mode == "convert":
            filter_str = f"{t('image_files')} (*.png *.jpg *.jpeg *.bmp *.tiff *.tif)"

        files, _ = QFileDialog.getOpenFileNames(
            self, t("select_files"), "", filter_str
        )
        if files:
            for file_path in files:
                if file_path not in self.file_list:
                    self.file_list.append(file_path)
                    self.rotations[file_path] = 0
            self._refresh_table()

    def _refresh_table(self):
        # Clear table without destroying data
        self.file_table.setRowCount(0)
        
        for row, file_path in enumerate(self.file_list):
            self.file_table.insertRow(row)
            
            # 0: Reorder
            reorder_container = QWidget()
            reorder_layout = QVBoxLayout(reorder_container)
            reorder_layout.setContentsMargins(2, 5, 2, 5)
            reorder_layout.setSpacing(5)
            
            btn_up = QPushButton("▲")
            btn_down = QPushButton("▼")
            for b in [btn_up, btn_down]:
                b.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
                b.setMinimumHeight(45)
                b.setStyleSheet("background-color: #7f8c8d; color: white; font-weight: bold; border-radius: 6px; font-size: 16px;")
                b.setCursor(Qt.CursorShape.PointingHandCursor)

            
            btn_up.clicked.connect(lambda checked=False, p=file_path: self._move_row(p, -1))
            btn_down.clicked.connect(lambda checked=False, p=file_path: self._move_row(p, 1))
            
            reorder_layout.addWidget(btn_up)
            reorder_layout.addWidget(btn_down)
            self.file_table.setCellWidget(row, 0, reorder_container)

            # 1: Preview
            thumb_label = QLabel()
            thumb_label.setFixedSize(330, 200)
            thumb_label.setScaledContents(False)
            thumb_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            thumb_label.setStyleSheet("border: 1px solid #7f8c8d; border-radius: 5px; background-color: #1e272e;")
            self.thumbnails[file_path] = thumb_label
            self.file_table.setCellWidget(row, 1, thumb_label)
            self._update_thumbnail(file_path)

            # 2: Path
            filename = os.path.basename(file_path)
            path_item = QTableWidgetItem(filename)
            path_item.setData(Qt.ItemDataRole.UserRole, file_path)
            path_item.setToolTip(file_path)
            path_item.setFlags(path_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.file_table.setItem(row, 2, path_item)
            
            # 3: Original Size
            orig_size = os.path.getsize(file_path)
            size_item = QTableWidgetItem(self._format_size(orig_size))
            size_item.setFlags(size_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.file_table.setItem(row, 3, size_item)

            # 4: Compression Level (ComboBox)
            level_container = QWidget()
            level_layout = QHBoxLayout(level_container)
            level_layout.setContentsMargins(5, 5, 5, 5)
            combo = QComboBox()
            combo.addItem(t("high"), "high")
            combo.addItem(t("normal"), "normal")
            combo.addItem(t("low"), "low")
            
            # Set current level
            current_level = self.compression_levels.get(file_path, "normal")
            index = combo.findData(current_level)
            if index >= 0: combo.setCurrentIndex(index)
            
            combo.currentIndexChanged.connect(lambda idx, p=file_path, c=combo: self._on_level_changed(p, c.itemData(idx)))
            level_layout.addWidget(combo)
            self.file_table.setCellWidget(row, 4, level_container)

            # 5: Estimated Size
            est_text = ""
            if file_path in self.estimated_sizes:
                est_val = self.estimated_sizes[file_path]
                est_text = self._format_size(est_val) if est_val is not None else "Error"
            elif file_path in self.workers:
                est_text = t("calculating")
            
            est_item = QTableWidgetItem(est_text)
            est_item.setFlags(est_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.file_table.setItem(row, 5, est_item)
            
            # 6: Rotation
            rot_container = QWidget()
            rot_layout = QHBoxLayout(rot_container)
            rot_layout.setContentsMargins(5, 5, 5, 5)
            rot_btn = QPushButton("⟳ " + t("rotation"))
            rot_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            rot_btn.setStyleSheet("padding: 10px; background-color: #3498db; color: white; border-radius: 6px; font-weight: bold; font-size: 14px;")
            rot_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            rot_btn.clicked.connect(lambda checked=False, p=file_path: self._rotate_image(p))
            rot_layout.addWidget(rot_btn)
            self.file_table.setCellWidget(row, 6, rot_container)

            # 7: Action
            remove_container = QWidget()
            remove_layout = QHBoxLayout(remove_container)
            remove_layout.setContentsMargins(5, 5, 5, 5)
            remove_text = t("remove") if t("remove") else "Remove"
            remove_btn = QPushButton(f"🗑 {remove_text}")
            remove_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            remove_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            remove_btn.setStyleSheet("background-color: #e74c3c; color: white; border-radius: 6px; padding: 10px; font-weight: bold; font-size: 14px;")
            remove_btn.clicked.connect(lambda checked=False, p=file_path: self._remove_file(p))
            remove_layout.addWidget(remove_btn)
            self.file_table.setCellWidget(row, 7, remove_container)

            if self.current_mode == "compress" and file_path not in self.workers and file_path not in self.estimated_sizes:
                self._start_estimation(file_path)

    def _move_row(self, path, delta):
        try:
            idx = self.file_list.index(path)
            new_idx = idx + delta
            if 0 <= new_idx < len(self.file_list):
                self.file_list[idx], self.file_list[new_idx] = self.file_list[new_idx], self.file_list[idx]
                self._refresh_table()
        except ValueError:
            pass

    def _remove_file(self, path):
        if path in self.file_list:
            self.file_list.remove(path)
            self.workers.pop(path, None)
            if path in self.rotations: del self.rotations[path]
            if path in self.thumbnails: del self.thumbnails[path]
            self._refresh_table()

    def _rotate_image(self, path):
        self.rotations[path] = (self.rotations.get(path, 0) + 90) % 360
        self._update_thumbnail(path)

    def _update_thumbnail(self, path):
        if path not in self.thumbnails: return
        pixmap = QPixmap(path)
        if pixmap.isNull(): return
        angle = self.rotations.get(path, 0)
        if angle != 0:
            transform = QTransform().rotate(angle)
            pixmap = pixmap.transformed(transform, Qt.TransformationMode.SmoothTransformation)
        thumb = pixmap.scaled(330, 200, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.thumbnails[path].setPixmap(thumb)

    def _start_estimation(self, file_path):
        level = self.compression_levels.get(file_path, "normal")
        worker = EstimationWorker(file_path, self.pdf_engine)
        worker.level = level
        worker.result_ready.connect(self._on_estimation_finished)
        worker.finished.connect(self._on_worker_stopped)
        self.workers[file_path] = worker # Track by path
        self.active_workers.add(worker)
        worker.start()

    def _on_level_changed(self, path, level):
        self.compression_levels[path] = level
        # Re-start estimation if in compress mode
        if self.current_mode == "compress":
            # Keep any previous thread alive until it exits; its result will
            # be ignored once a newer worker replaces it in this mapping.
            self.workers.pop(path, None)
            if path in self.estimated_sizes:
                del self.estimated_sizes[path]
            
            # Find row
            try:
                row = self.file_list.index(path)
                # Update UI to "Calculating" immediately
                item = self.file_table.item(row, 5)
                if item: item.setText(t("calculating"))
                self._start_estimation(path)
            except ValueError:
                pass

    @pyqtSlot(str, object)
    def _on_estimation_finished(self, file_path, size):
        # Ignore results from superseded requests or files no longer displayed.
        if self.workers.get(file_path) is not self.sender():
            return

        self.estimated_sizes[file_path] = size
        self.workers.pop(file_path, None)
        try:
            curr_row = self.file_list.index(file_path)
            item = self.file_table.item(curr_row, 5)
            if item:
                item.setText(self._format_size(size) if size is not None else "Error")
        except (ValueError, OSError):
            pass

    @pyqtSlot()
    def _on_worker_stopped(self):
        worker = self.sender()
        if worker is not None:
            self.active_workers.discard(worker)

    def _run_action(self):
        if not self.file_list:
            QMessageBox.warning(self, t("attention"), t("no_files_warning"))
            return
        if self.current_mode == "compress": self._process_compress()
        elif self.current_mode == "convert": self._process_convert()
        elif self.current_mode == "rename": self._process_rename()

    def _process_compress(self):
        processed_count = 0
        for path in self.file_list:
            level = self.compression_levels.get(path, "normal")
            if self.pdf_engine.compress_pdf(path, level):
                processed_count += 1
        QMessageBox.information(self, t("completed"), t("compression_success").format(processed_count))

    def _process_convert(self):
        files_data = [(path, self.rotations.get(path, 0)) for path in self.file_list]
        output_name, ok = QInputDialog.getText(self, t("output_name_title"), t("output_name_prompt"))
        if ok and output_name:
            if not output_name.lower().endswith(".pdf"): output_name += ".pdf"
            if self.pdf_engine.convert_images_to_pdf(files_data, output_name):
                QMessageBox.information(self, t("completed"), t("conversion_success").format(output_name))

    def _process_rename(self):
        prefix, ok = QInputDialog.getText(self, t("prefix_title"), t("prefix_prompt"))
        if ok and prefix:
            total_renamed = 0
            # We must use a copy since we'll modify self.file_list
            old_list = list(self.file_list)
            for path in old_list:
                directory = os.path.dirname(path)
                filename = os.path.basename(path)
                new_path = os.path.join(directory, f"{prefix}_{filename}")
                if not os.path.exists(new_path):
                    os.rename(path, new_path)
                    # Update data
                    idx = self.file_list.index(path)
                    self.file_list[idx] = new_path
                    # Move rotation data
                    if path in self.rotations:
                        self.rotations[new_path] = self.rotations.pop(path)
                    total_renamed += 1
            self._refresh_table()
            QMessageBox.information(self, t("completed"), t("renaming_success").format(total_renamed))
