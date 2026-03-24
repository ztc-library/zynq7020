import matplotlib
matplotlib.use('TkAgg')  # 或 'Agg' 根据需求选择

import matplotlib.pyplot as plt
import numpy as np



def plot_fft_from_files(real_file, imag_file):
    # 读取实部数据
    with open(real_file, 'r') as f:
        real_lines = f.readlines()
    real_data = [int(line.strip(), 16) for line in real_lines]

    # 转换为有符号整数 (32位)
    real_data = [val if val < 0x80000000 else val - 0x100000000 for val in real_data]

    # 读取虚部数据
    with open(imag_file, 'r') as f:
        imag_lines = f.readlines()
    imag_data = [int(line.strip(), 16) for line in imag_lines]
    imag_data = [val if val < 0x80000000 else val - 0x100000000 for val in imag_data]

    # 创建复数数组
    fft_result = np.array(real_data) + 1j * np.array(imag_data)

    # 计算幅度谱
    magnitude = np.abs(fft_result)

    # 绘图
    plt.figure(figsize=(12, 6))

    plt.subplot(211)
    plt.plot(np.real(fft_result), 'b', label='Real')
    plt.plot(np.imag(fft_result), 'r', label='Imaginary')
    plt.title('FFT Real and Imaginary Components')
    plt.xlabel('Sample Index')
    plt.ylabel('Amplitude')
    plt.legend()
    plt.grid(True)

    plt.subplot(212)
    plt.plot(magnitude)
    plt.title('FFT Magnitude Spectrum')
    plt.xlabel('Frequency Bin')
    plt.ylabel('Magnitude')
    plt.grid(True)

    plt.tight_layout()
    plt.show()


# 使用示例
plot_fft_from_files('fft_real_output.txt', 'fft_imag_output.txt')
