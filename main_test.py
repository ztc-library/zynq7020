import serial
import time
import numpy as np
import matplotlib.pyplot as plt
from drive_serial import SerialDevice
import drive_serial
import threading
import queue
import traceback  # 用于错误堆栈打印
import csv
import time
import matplotlib
import struct  # 用于浮点数到字节的转换

matplotlib.use('TkAgg')  # 或 'Agg' 根据需求选择

# 全局变量
stop_receiving = threading.Event()
data_queue = queue.Queue()  # 用于存储接收到的原始字节数据
received_bytes = bytearray()  # 累积接收的字节数据
expected_bytes = 64  # 16个浮点数，每个4字节 (保持不变，因为接收的是结果矩阵)
plot_ready = False


def float_to_hex_binary(float_val):
    """将浮点数转换为32位二进制和十六进制表示 - 使用大端序"""
    # 将浮点数打包为4字节（32位）- 使用大端序
    packed = struct.pack('>f', float_val)  # 大端字节序

    # 转换为二进制字符串
    binary_str = ''.join(f'{b:08b}' for b in packed)

    # 转换为十六进制字符串
    hex_str = ''.join(f'{b:02x}' for b in packed)

    return binary_str, hex_str


def bytes_to_float(byte_data):
    """将4字节数据转换为浮点数 - 使用大端序"""
    # 将字节转换为浮点数（大端序）
    return struct.unpack('>f', byte_data)[0]


def create_matrix_data(matrix1, matrix2):
    """将两个4x4矩阵转换为要发送的十六进制数据，第二个矩阵的最后一个数多发一次"""
    hex_data = ""

    # 处理第一个矩阵
    for row in matrix1:
        for val in row:
            binary_str, hex_str = float_to_hex_binary(val)
            hex_data += hex_str
            print(f"浮点数 {val} -> 二进制: {binary_str} -> 十六进制: {hex_str}")

    # 处理第二个矩阵
    for i, row in enumerate(matrix2):
        for j, val in enumerate(row):
            binary_str, hex_str = float_to_hex_binary(val)
            hex_data += hex_str
            print(f"浮点数 {val} -> 二进制: {binary_str} -> 十六进制: {hex_str}")

            # 如果是第二个矩阵的最后一个元素，再发送一次
            if i == len(matrix2) - 1 and j == len(row) - 1:
                hex_data += hex_str
                print(f"额外发送一次最后一个元素: {val} -> 十六进制: {hex_str}")

    return hex_data


def data_received_callback(data):
    """数据接收回调函数"""
    global received_bytes, plot_ready

    try:
        # 添加到累积缓冲区
        received_bytes.extend(data)

        # 如果累积到足够数据，放入队列供主线程处理
        if len(received_bytes) >= expected_bytes and not plot_ready:
            # 只取需要的字节数
            full_data = received_bytes[:expected_bytes]
            data_queue.put(full_data)
            plot_ready = True

            # 保留剩余数据
            received_bytes = received_bytes[expected_bytes:]

        # 打印接收状态
        print(f"已接收: {len(received_bytes)}/{expected_bytes} 字节", end='\r')

    except Exception as e:
        print(f"数据处理错误: {str(e)}")
        traceback.print_exc()


def process_matrix_result(byte_data):
    """处理矩阵乘法结果数据"""
    try:
        # 确保数据长度正确
        if len(byte_data) != expected_bytes:
            print(f"数据长度错误: 期望 {expected_bytes} 字节, 实际 {len(byte_data)} 字节")
            return

        # 将字节数据转换为浮点数
        float_values = []
        hex_values = []

        for i in range(0, len(byte_data), 4):
            # 提取4字节
            four_bytes = byte_data[i:i + 4]

            # 转换为浮点数
            float_val = bytes_to_float(four_bytes)
            float_values.append(float_val)

            # 转换为十六进制字符串用于显示
            hex_val = ''.join(f'{b:02x}' for b in four_bytes)
            hex_values.append(hex_val)

        # 将结果重塑为4x4矩阵
        result_matrix = np.array(float_values).reshape(4, 4)

        # 打印结果
        print("\n矩阵乘法结果:")
        print(result_matrix)

        # 打印每个元素的详细信息和十六进制表示
        print("\n详细结果:")
        for i in range(4):
            for j in range(4):
                idx = i * 4 + j
                print(f"C[{i}][{j}] = {float_values[idx]:.6f} (十六进制: 0x{hex_values[idx]})")

        # 保存结果到文件
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        csv_filename = f"matrix_result_{timestamp}.csv"

        with open(csv_filename, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['Row', 'Column', 'Value', 'Hex Value'])  # 标题行

            for i in range(4):
                for j in range(4):
                    idx = i * 4 + j
                    writer.writerow([i, j, float_values[idx], f"0x{hex_values[idx]}"])

        print(f"已保存结果到: {csv_filename}")

        # 可视化结果（可选）
        plt.figure(figsize=(10, 8))
        plt.imshow(result_matrix, cmap='viridis')
        plt.colorbar(label='Value')
        plt.title('Matrix Multiplication Result')
        plt.xlabel('Column')
        plt.ylabel('Row')

        # 在图上添加数值
        for i in range(4):
            for j in range(4):
                plt.text(j, i, f'{result_matrix[i, j]:.2f}',
                         ha='center', va='center', color='white')

        plt.tight_layout()
        plt.savefig(f'matrix_result_{timestamp}.png')
        plt.show()

        print("矩阵结果处理完成")

    except Exception as e:
        print(f"矩阵结果处理错误: {str(e)}")
        traceback.print_exc()  # 打印完整的错误堆栈


# 验证字节到浮点数的转换
def verify_conversion():
    """验证字节到浮点数的转换是否正确"""
    # 测试 10.0 的字节表示（大端序）
    test_bytes = bytes.fromhex("41200000")
    expected_float = 10.0

    result = bytes_to_float(test_bytes)
    print(f"测试转换: 字节 41200000 -> 浮点数 {result}")
    print(f"期望值: {expected_float}, 实际值: {result}, 是否相等: {abs(result - expected_float) < 1e-6}")

    # 测试其他值
    test_values = {
        "41d00000": 26.0,
        "42280000": 42.0,
        "42680000": 58.0
    }

    for hex_val, expected in test_values.items():
        test_bytes = bytes.fromhex(hex_val)
        result = bytes_to_float(test_bytes)
        print(f"字节 {hex_val} -> 浮点数 {result}, 期望: {expected}, 正确: {abs(result - expected) < 1e-6}")


# 示例使用
if __name__ == "__main__":
    # 首先验证转换是否正确
    verify_conversion()

    # 扫描串口
    serial_ports = drive_serial.scan_serial_ports()
    if serial_ports:
        print("可用串口:")
        for device, description in serial_ports:
            print(f"{device} - {description}")

    # 选择串口
    port = "COM24"
    baud_rate = 115200

    # 创建两个4x4浮点数矩阵
    matrix1 = [
        [1.2, 2.4, 3.6, 4.0],
        [5.0, 6.0, 7.0, 8.0],
        [9.7, 10.9, 11.3, 12.0],
        [13.0, 14.3, 15.2, 16.0]
    ]

    matrix2 = [
        [3.7, 1.5, 1.0, 1.0],
        [1.0, 1.0, 1.0, 1.0],
        [1.2, 1.0, 2.5, 1.6],
        [1.0, 1.8, 1.9, 1.0]
    ]

    # 将矩阵转换为十六进制数据
    hex_data = create_matrix_data(matrix1, matrix2)
    print(f"生成的十六进制数据: {hex_data}")
    print(f"总共发送 {len(hex_data) // 8} 个浮点数")  # 每个浮点数8个十六进制字符

    # 将十六进制数据写入临时文件
    temp_file = "temp_matrix_data.txt"
    with open(temp_file, 'w') as f:
        # 每行写入4个字节(8个十六进制字符)
        for i in range(0, len(hex_data), 8):
            line = hex_data[i:i + 8]
            f.write(line + '\n')

    file_path = temp_file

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
            receive_thread.daemon = True
            receive_thread.start()
            print("串口接收线程已启动...")

            # 发送数据（使用您现有的发送函数）
            print("发送矩阵数据...")
            drive_serial.send_hex_data_using_existing_port(sp, file_path, bytes_per_line=4)

            # 主循环
            print("等待接收矩阵结果... (按Ctrl+C停止)")
            while True:
                # 检查是否有完整的数据集
                if plot_ready:
                    # 从队列获取数据
                    byte_data = data_queue.get()

                    # 处理并显示矩阵结果
                    process_matrix_result(byte_data)

                    # 重置标志
                    plot_ready = False
                    received_bytes = bytearray()  # 清空缓冲区

                # 短暂休眠避免高CPU占用
                time.sleep(0.1)

        except KeyboardInterrupt:
            print("\n用户中断程序")
        except Exception as e:
            print(f"错误: {str(e)}")
            traceback.print_exc()
        finally:
            # 停止接收线程
            stop_receiving.set()
            receive_thread.join(timeout=1.0)
            sp.close()
            # 删除临时文件
            import os

            if os.path.exists(temp_file):
                os.remove(temp_file)
            print("串口已关闭，临时文件已删除")
