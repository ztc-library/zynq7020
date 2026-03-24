import serial
from serial import Serial
from serial.tools import list_ports
import time

# drive_serial.py (新增函数)
def send_hex_data_using_existing_port(serial_device, file_path, bytes_per_line=4):
    """使用已打开的串口设备发送十六进制数据"""
    try:
        # 1. 读取文件内容
        with open(file_path, 'r') as file:
            hex_lines = [line.strip() for line in file.readlines()]

        # 2. 根据字节数确定预期长度
        expected_length = bytes_per_line * 2  # 每个字节用2个十六进制字符表示

        # 3. 过滤有效行并转换为字节数据
        hex_data = []
        for line in hex_lines:
            clean_line = line.strip().replace(" ", "").upper()
            # 检查长度和内容
            if len(clean_line) == expected_length and all(c in "0123456789ABCDEF" for c in clean_line):
                # 处理大端序的32位数据
                for i in range(0, expected_length, 8):
                    chunk = clean_line[i:i + 8]
                    # 将32位数据转换为4字节
                    hex_data.append(bytes.fromhex(chunk))
            # 可选：支持旧格式（2字节）
            elif len(clean_line) == 4 and all(c in "0123456789ABCDEF" for c in clean_line):
                hex_data.append(bytes.fromhex(clean_line))

        if not hex_data:
            print("未找到有效十六进制数据")
            return

        # 4. 连接所有字节数据
        data_to_send = b''.join(hex_data)
        print(f"准备发送 {len(hex_data)} 个数据块，共 {len(data_to_send)} 字节")

        # 5. 使用已打开的串口发送数据
        serial_device.write(data_to_send)
        print(f"已发送 {len(data_to_send)} 字节数据")

        # 6. 可选：等待并读取响应
        time.sleep(0.5)  # 增加等待时间确保设备响应
        if serial_device.serial.in_waiting:
            response = serial_device.read(serial_device.serial.in_waiting)
            print(f"设备响应: {response.hex().upper()}")

    except Exception as e:
        print(f"发送数据时出错: {str(e)}")

def scan_serial_ports():
    ports = list_ports.comports()
    for port in ports:     # ListPortInfo
        print(port.device, port.description, port.hwid, port.vid, port.pid, port.serial_number, port.location)
    return [(port.device, port.description) for port in ports]


class SerialDevice:
    def __init__(self, port, baud_rate=9600, timeout=None):
        self.port = port
        self.baud_rate = baud_rate
        self.timeout = timeout
        self.serial: Serial = None

    def open(self):          # 打开串口  成功（True,成功消息） 失败（False，失败消息）
        try:
            self.serial = serial.Serial(self.port, self.baud_rate, timeout=self.timeout)
            if self.serial.is_open:
                # print(f"Serial port {self.port} opened successfully.")
                return True, f"Serial port {self.port} opened successfully."
        except serial.SerialException as e:
            print("请检查设备是否连接，或端口被其他软件占用，Failed to open serial port:", str(e))
            return False, str(e)

        return False, f"Serial port {self.port} open failed."

    def close(self):
        if self.serial and self.serial.is_open:
            self.serial.close()
            print("Serial port closed.")
        else:
            print("Serial port is not open.")

    def write(self, data):    # 发送数据   发送二进制数据
        if not self.serial or not self.serial.is_open:
            print("Serial port is not open.")
            return None

        try:
            self.serial.write(data)
            print("Data written:", data)
        except serial.SerialException as e:
            print("Failed to write data:", str(e))

    def flush(self):    # 清空缓存区
        if not self.serial or not self.serial.is_open:
            print("Serial port is not open.")
            return None

        self.serial.flush()

    def read(self, num_bytes): # 读取指定字节数
        if not self.serial or not self.serial.is_open:
            print("Serial port is not open.")
            return None
        try:
            return self.serial.read(num_bytes)
        except serial.SerialException as e:
            print("Failed to read data:", str(e))

        return None

    def read_bytes(self):      # 读取所有可用字节
        if not self.serial or not self.serial.is_open:
            print("Serial port is not open.")
            return None
        try:
            # 判断是否有数据
            while self.serial.in_waiting <= 0:
                pass

            return self.serial.read(self.serial.in_waiting)
        except serial.SerialException as e:
            print("Failed to read data:", str(e))

        return None

    def readline(self):
        if not self.serial or not self.serial.is_open:
            print("Serial port is not open.")
            return

        try:
            return self.serial.readline()
        except Exception as e:
            print("Failed to read data:", str(e))

        return None

    def is_open(self):
        if not self.serial:
            return False

        return self.serial.is_open

####################################### 添加的接收函数 ######################################

    def read_hex(self, num_bytes, format_hex=True):
        """
        读取指定字节数的十六进制数据
        :param num_bytes: 要读取的字节数
        :param format_hex: 是否格式化输出（添加空格分隔）
        :return: 十六进制字符串或原始字节
        """
        data = self.read(num_bytes)
        if data is None:
            return None

        if format_hex:
            hex_str = data.hex().upper()
            return ' '.join(hex_str[i:i + 2] for i in range(0, len(hex_str), 2))
        return data

    def read_all_hex(self, format_hex=True):
        """
        读取所有可用字节的十六进制数据
        :param format_hex: 是否格式化输出（添加空格分隔）
        :return: 十六进制字符串或原始字节
        """
        data = self.read_bytes()
        if data is None:
            return None

        if format_hex:
            hex_str = data.hex().upper()
            return ' '.join(hex_str[i:i + 2] for i in range(0, len(hex_str), 2))
        return data

    def continuous_receive(self, callback, stop_event=None):
        """
        持续接收数据（建议在单独线程中运行）
        :param callback: 数据接收回调函数 callback(data: bytes)
        :param stop_event: 停止事件（threading.Event）
        """
        if not self.serial or not self.serial.is_open:
            print("串口未打开")
            return

        try:
            while stop_event is None or not stop_event.is_set():
                if self.serial.in_waiting > 0:
                    data = self.serial.read(self.serial.in_waiting)
                    callback(data)
                time.sleep(0.01)  # 避免CPU占用过高
        except Exception as e:
            print(f"持续接收错误: {str(e)}")

if __name__ == '__main__':

    # 示例用法
    serial_ports = scan_serial_ports()
    if len(serial_ports) > 0:
        print("Available serial serial_ports:")
        for device, description in serial_ports:
            print(device, "-->", description)
    else:
        print("No serial serial_ports found.")

    # 示例用法
    sp = SerialDevice("COM23", baud_rate=115200, timeout=3)  # 替换为您的串口名称、波特率和超时时间
    success, message = sp.open()
    print("Open serial port:", message)
    if success:
        try:
            sp.write("AT+GMR\r\n".encode("GBK"))  # 发送数据
            # print(sp.readline())  # 读取10个字节的数据
            while True:
                data = sp.readline()
                # data = sp.read_bytes()
                if data:
                    print(data.decode("GBK"), end="")
                else:
                    break
        except Exception as e:
            print("Error:", str(e))
        finally:
            sp.close()
