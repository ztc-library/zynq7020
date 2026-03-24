import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QPushButton, QTextEdit,
                             QVBoxLayout, QWidget, QLabel, QStatusBar, QFileDialog)
from PyQt5.QtCore import QThread, pyqtSignal
import drive_serial
import threading
import queue
import traceback
import time
import numpy as np
import matplotlib.pyplot as plt
import csv
import os
import matplotlib
matplotlib.use('TkAgg')  # 或 'Agg' 根据需求选择

# 全局变量
stop_receiving = threading.Event()
data_queue = queue.Queue()
received_data = bytearray()
expected_bytes = 8192  # 1024个实部点 + 1024个虚部点，每个点4字节
plot_ready = False


def process_fft_data(data):
    """处理FFT数据并显示独立绘图窗口"""
    try:
        # 确保数据长度正确
        if len(data) != expected_bytes:
            print(f"数据长度错误: 期望 {expected_bytes} 字节, 实际 {len(data)} 字节")
            return "数据长度错误"

        # 解析为32位有符号整数 (大端序)
        int_data = np.frombuffer(data, dtype='>i4')  # 大端32位有符号整数

        # 检查数据点数量
        if len(int_data) != 2048:
            print(f"数据点数量错误: 期望 2048 点, 实际 {len(int_data)} 点")
            return "数据点数量错误"

        # 分离实部和虚部
        real_parts = int_data[:1024]  # 前1024个点为实部
        imag_parts = int_data[1024:]  # 后1024个点为虚部

        # 创建独立绘图窗口
        plt.figure(figsize=(12, 8))

        # 绘制实部
        plt.subplot(211)
        plt.plot(real_parts, 'b-', linewidth=1.0)
        plt.title('FFT Real Part')
        plt.xlabel('Sample Index')
        plt.ylabel('Amplitude')
        plt.grid(True)

        # 绘制虚部
        plt.subplot(212)
        plt.plot(imag_parts, 'r-', linewidth=1.0)
        plt.title('FFT Imaginary Part')
        plt.xlabel('Sample Index')
        plt.ylabel('Amplitude')
        plt.grid(True)

        plt.tight_layout()

        # 保存为CSV文件
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        csv_filename = f"fft_data_{timestamp}.csv"
        save_dir = "fft_data"

        # 创建保存目录
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        csv_path = os.path.join(save_dir, csv_filename)

        with open(csv_path, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['Index', 'Real', 'Imaginary'])  # 标题行

            for i in range(len(real_parts)):
                writer.writerow([i, real_parts[i], imag_parts[i]])

        # 显示绘图窗口
        plt.show()

        # 返回数据统计信息
        # stats = (
        #     f"实部 - 点数: {len(real_parts)}, 最小值: {np.min(real_parts)}, "
        #     f"最大值: {np.max(real_parts)}, 均值: {np.mean(real_parts):.2f}\n"
        #     f"虚部 - 点数: {len(imag_parts)}, 最小值: {np.min(imag_parts)}, "
        #     f"最大值: {np.max(imag_parts)}, 均值: {np.mean(imag_parts):.2f}\n"
        #     f"已保存CSV格式数据到: {csv_path}"
        # )

        # return f"FFT数据处理完成\n{stats}"

    except Exception as e:
        traceback.print_exc()
        return f"FFT数据处理错误: {str(e)}"


class SerialThread(QThread):
    update_signal = pyqtSignal(str)
    data_received = pyqtSignal(bytearray)

    def __init__(self, port, baud_rate, file_path, parent=None):
        super().__init__(parent)
        self.port = port
        self.baud_rate = baud_rate
        self.file_path = file_path
        self.sp = None
        self.running = False
        self.receive_thread = None

    def run(self):
        global received_data, plot_ready

        self.running = True
        try:
            # 创建并打开串口
            self.sp = drive_serial.SerialDevice(self.port, baud_rate=self.baud_rate, timeout=3)
            success, message = self.sp.open()
            self.update_signal.emit(f"打开串口: {message}")

            if success:
                # 启动接收线程
                stop_receiving.clear()
                self.receive_thread = threading.Thread(
                    target=self.sp.continuous_receive,
                    args=(self.data_received_callback, stop_receiving)
                )
                self.receive_thread.daemon = True
                self.receive_thread.start()
                self.update_signal.emit("串口接收线程已启动...")

                # 发送数据
                self.update_signal.emit("发送数据...")
                drive_serial.send_hex_data_using_existing_port(self.sp, self.file_path, bytes_per_line=4)

                # 主循环
                self.update_signal.emit("等待接收数据...")
                while self.running:
                    # 检查是否有完整的数据集
                    if plot_ready:
                        # 从全局变量获取数据
                        full_data = received_data[:expected_bytes]
                        self.data_received.emit(full_data)

                        # 重置标志
                        plot_ready = False
                        received_data = received_data[expected_bytes:]  # 保留剩余数据

                    time.sleep(0.1)
        except Exception as e:
            self.update_signal.emit(f"错误: {str(e)}")
            traceback.print_exc()
        finally:
            self.stop()

    def data_received_callback(self, data):
        """数据接收回调函数"""
        global received_data, plot_ready

        try:
            # 添加到累积缓冲区
            received_data.extend(data)
            #self.update_signal.emit(f"已接收: {expected_bytes} 字节")

            # 如果累积到足够数据，设置标志
            if len(received_data) >= expected_bytes and not plot_ready:
                plot_ready = True

        except Exception as e:
            self.update_signal.emit(f"数据处理错误: {str(e)}")

    def stop(self):
        self.running = False
        if self.sp:
            # 停止接收线程
            stop_receiving.set()
            if self.receive_thread:
                self.receive_thread.join(timeout=1.0)
            self.sp.close()
            self.update_signal.emit("串口已关闭")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FFT上位机")
        self.setGeometry(100, 100, 800, 600)

        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # 状态标签
        self.status_label = QLabel("系统状态: 就绪")
        layout.addWidget(self.status_label)

        # 文本显示框
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        layout.addWidget(self.text_edit)

        # 按钮布局
        button_layout = QVBoxLayout()

        # 扫描串口按钮
        self.scan_button = QPushButton("扫描可用串口")
        self.scan_button.clicked.connect(self.scan_serial_ports)
        button_layout.addWidget(self.scan_button)

        # 选择文件按钮
        self.file_button = QPushButton("选择数据文件")
        self.file_button.clicked.connect(self.select_file)
        button_layout.addWidget(self.file_button)

        # 发送按钮
        self.send_button = QPushButton("发送数据并接收FFT结果")
        self.send_button.clicked.connect(self.start_sending)
        self.send_button.setEnabled(False)
        button_layout.addWidget(self.send_button)

        layout.addLayout(button_layout)

        # 状态栏
        self.statusBar().showMessage("就绪")

        # 初始化变量
        self.serial_thread = None
        self.file_path = ""
        self.port = ""
        self.baud_rate = 115200
        self.available_ports = []

    def scan_serial_ports(self):
        self.available_ports = drive_serial.scan_serial_ports()
        if self.available_ports:
            self.text_edit.append("可用串口:")
            for device, description in self.available_ports:
                self.text_edit.append(f"{device} - {description}")
                # 默认选择第一个串口
                if not self.port:
                    self.port = device
            self.statusBar().showMessage(f"已扫描到 {len(self.available_ports)} 个串口，默认选择: {self.port}")
        else:
            self.text_edit.append("未找到可用串口")
            self.statusBar().showMessage("未找到可用串口")

    def select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择数据文件", "", "Text Files (*.txt)"
        )
        if file_path:
            self.file_path = file_path
            self.text_edit.append(f"已选择文件: {file_path}")
            self.send_button.setEnabled(True)
            self.statusBar().showMessage(f"已选择文件: {file_path}")

    def start_sending(self):
        if not self.port:
            self.text_edit.append("请先扫描并选择串口")
            return

        if not self.file_path:
            self.text_edit.append("请先选择数据文件")
            return

        # 禁用按钮防止重复操作
        self.scan_button.setEnabled(False)
        self.file_button.setEnabled(False)
        self.send_button.setEnabled(False)

        # 清空之前的数据
        global received_data, plot_ready
        received_data = bytearray()
        plot_ready = False

        # 创建并启动串口线程
        self.serial_thread = SerialThread(self.port, self.baud_rate, self.file_path)
        self.serial_thread.update_signal.connect(self.update_text_edit)
        self.serial_thread.data_received.connect(self.show_fft_plot)
        self.serial_thread.finished.connect(self.thread_finished)
        self.serial_thread.start()

        self.text_edit.append("开始发送数据并接收FFT结果...")
        self.status_label.setText("系统状态: 数据发送中...")

    def update_text_edit(self, message):
        self.text_edit.append(message)
        self.statusBar().showMessage(message)

    def show_fft_plot(self, data):
        """处理FFT数据并显示独立绘图窗口"""
        try:
            # 处理数据并显示绘图
            result = process_fft_data(data)
            self.text_edit.append(result)
            self.status_label.setText("系统状态: FFT数据处理完成")
        except Exception as e:
            self.text_edit.append(f"绘图错误: {str(e)}")
            traceback.print_exc()

    def thread_finished(self):
        # 重新启用按钮
        self.scan_button.setEnabled(True)
        self.file_button.setEnabled(True)
        self.send_button.setEnabled(True)
        self.text_edit.append("操作完成")
        self.status_label.setText("系统状态: 操作完成")

    def closeEvent(self, event):
        # 确保在关闭窗口时停止线程
        if self.serial_thread and self.serial_thread.isRunning():
            self.serial_thread.stop()
            self.serial_thread.quit()
            self.serial_thread.wait(2000)  # 等待线程结束
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
