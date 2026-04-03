import os
import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QListWidget, QTextEdit,
    QRadioButton, QProgressBar, QGroupBox, QMessageBox
)
from PySide6.QtCore import QThread, Signal

from csv_converter import detect_encoding, convert_to_utf8


class ConvertWorker(QThread):
    progress = Signal(int)
    log = Signal(str)
    finished = Signal(int, int)
    file_processed = Signal(str, str, str)

    def __init__(self, files, utf8_with_bom):
        super().__init__()
        self.files = files
        self.utf8_with_bom = utf8_with_bom

    def run(self):
        success_count = 0
        fail_count = 0

        for i, file_path in enumerate(self.files):
            try:
                self.log.emit(f"正在处理: {file_path}")
                original_encoding, _ = detect_encoding(file_path)
                self.file_processed.emit(file_path, original_encoding, "转换中...")

                convert_to_utf8(file_path, file_path, self.utf8_with_bom)

                self.file_processed.emit(file_path, original_encoding, "完成")
                self.log.emit(f"✓ {Path(file_path).name} ({original_encoding} -> UTF-8) 转换成功")
                success_count += 1

            except Exception as e:
                self.file_processed.emit(file_path, "未知", f"失败: {str(e)}")
                self.log.emit(f"✗ {Path(file_path).name} 转换失败: {str(e)}")
                fail_count += 1

            self.progress.emit(int((i + 1) / len(self.files) * 100))

        self.finished.emit(success_count, fail_count)


class CSVConverterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.files = []
        self.worker = None
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("CSV UTF-8 批量转换工具")
        self.setMinimumSize(800, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        file_group = QGroupBox("文件选择")
        file_layout = QVBoxLayout()

        select_file_btn = QPushButton("选择CSV文件")
        select_file_btn.clicked.connect(self.select_files)
        file_layout.addWidget(select_file_btn)

        select_folder_btn = QPushButton("选择文件夹")
        select_folder_btn.clicked.connect(self.select_folder)
        file_layout.addWidget(select_folder_btn)

        file_group.setLayout(file_layout)
        layout.addWidget(file_group)

        self.file_list_widget = QListWidget()
        layout.addWidget(QLabel("待处理文件列表:"))
        layout.addWidget(self.file_list_widget)

        clear_btn = QPushButton("清空列表")
        clear_btn.clicked.connect(self.clear_list)
        layout.addWidget(clear_btn)

        encoding_group = QGroupBox("UTF-8编码选项")
        encoding_layout = QHBoxLayout()
        self.bom_radio = QRadioButton("UTF-8 with BOM (Excel兼容)")
        self.nobom_radio = QRadioButton("UTF-8 without BOM")
        self.bom_radio.setChecked(True)
        encoding_layout.addWidget(self.bom_radio)
        encoding_layout.addWidget(self.nobom_radio)
        encoding_group.setLayout(encoding_layout)
        layout.addWidget(encoding_group)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        convert_btn = QPushButton("开始转换")
        convert_btn.clicked.connect(self.start_conversion)
        layout.addWidget(convert_btn)

        layout.addWidget(QLabel("转换日志:"))
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        layout.addWidget(self.log_text)

    def select_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "选择CSV文件", "", "CSV Files (*.csv)"
        )
        if files:
            self.add_files(files)

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "选择文件夹")
        if folder:
            csv_files = []
            for root, _, files in os.walk(folder):
                for file in files:
                    if file.lower().endswith('.csv'):
                        csv_files.append(os.path.join(root, file))
            self.add_files(csv_files)

    def add_files(self, files):
        for file in files:
            if file not in self.files:
                self.files.append(file)
                self.file_list_widget.addItem(file)
                try:
                    encoding, _ = detect_encoding(file)
                    self.log_text.append(f"检测到 {Path(file).name}: {encoding}")

                    current_item = self.file_list_widget.item(self.file_list_widget.count() - 1)
                    if current_item:
                        current_item.setText(f"{file} [{encoding}]")
                except Exception as e:
                    self.log_text.append(f"检测 {Path(file).name} 编码失败: {str(e)}")

    def clear_list(self):
        self.files.clear()
        self.file_list_widget.clear()
        self.progress_bar.setValue(0)

    def start_conversion(self):
        if not self.files:
            QMessageBox.warning(self, "警告", "请先添加CSV文件！")
            return

        self.convert_btn = self.sender()
        self.convert_btn.setEnabled(False)
        self.progress_bar.setValue(0)

        utf8_with_bom = self.bom_radio.isChecked()

        self.worker = ConvertWorker(self.files.copy(), utf8_with_bom)
        self.worker.progress.connect(self.update_progress)
        self.worker.log.connect(self.append_log)
        self.worker.finished.connect(self.conversion_finished)
        self.worker.file_processed.connect(self.update_file_item)
        self.worker.start()

    def update_progress(self, value):
        self.progress_bar.setValue(value)

    def append_log(self, message):
        self.log_text.append(message)

    def update_file_item(self, file_path, encoding, status):
        for i in range(self.file_list_widget.count()):
            item = self.file_list_widget.item(i)
            if file_path in item.text():
                item.setText(f"{file_path} [{encoding}] - {status}")
                break

    def conversion_finished(self, success, fail):
        self.convert_btn.setEnabled(True)
        QMessageBox.information(
            self, "完成",
            f"转换完成！\n成功: {success} 个文件\n失败: {fail} 个文件"
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CSVConverterApp()
    window.show()
    sys.exit(app.exec())