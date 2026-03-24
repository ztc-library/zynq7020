import serial
import time
import numpy as np
import matplotlib.pyplot as plt
from drive_serial import SerialDevice
import drive_serial
import threading

stop_receiving = threading.Event()
def data_received_callback(data):
    """数据接收回调函数"""
    try:
        # 转换为格式化的十六进制字符串
        hex_str = data.hex().upper()
        formatted_hex = ' '.join([hex_str[i:i + 2] for i in range(0, len(hex_str), 2)])

        # 同时显示原始字节和ASCII（如果有可打印字符）
        ascii_repr = ''.join([chr(b) if 32 <= b <= 126 else '.' for b in data])

        print(f"接收: {formatted_hex} | {ascii_repr}")

        # 这里可以添加你的数据处理逻辑
        # 例如：解析特定协议、更新UI等

    except Exception as e:
        print(f"数据处理错误: {str(e)}")


# 示例使用
if __name__ == "__main__":
        # 扫描串口
        serial_ports = drive_serial.scan_serial_ports()
        if serial_ports:
            print("可用串口:")
            for device, description in serial_ports:
                print(f"{device} - {description}")

        # 选择COM3
        port = "COM3"
        baud_rate = 115200
        file_path = r"F:\Host_computer\signal_combined_corrected.txt"

        # 创建串口设备
        sp = SerialDevice(port, baud_rate=baud_rate, timeout=3)
        success, message = sp.open()
        print(f"打开串口: {message}")

        if success:
            try:
                # 启动接收线程
                stop_receiving.clear()
                receive_thread = threading.Thread(
                    target=sp.continuous_receive,
                    args=(data_received_callback, stop_receiving)
                )
                receive_thread.daemon = True  # 设置为守护线程，主程序退出时自动结束
                receive_thread.start()
                print("串口接收线程已启动...")

                # 发送数据
                print("发送数据...")
                drive_serial.send_hex_data_using_existing_port(sp, file_path, bytes_per_line=4)

                # 主线程继续运行，这里可以添加其他逻辑
                # 例如：等待用户输入、处理其他任务等
                print("按回车键停止程序...")
                input()  # 等待用户输入以停止程序

            except Exception as e:
                print(f"错误: {str(e)}")
            finally:
                # 停止接收线程
                stop_receiving.set()
                receive_thread.join(timeout=1.0)  # 等待线程结束
                sp.close()
                print("串口已关闭")
