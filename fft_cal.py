import numpy as np
import matplotlib.pyplot as plt
import csv
import time
import os
import matplotlib
matplotlib.use('TkAgg')  # 或 'Agg' 根据需求选择

def process_fft_data(real_file, imag_file):
    """从文本文件读取FFT数据并绘制实部和虚部图"""
    try:
        # 读取实部数据文件
        with open(real_file, 'r') as f:
            real_lines = f.readlines()
            real_parts = []
            for line in real_lines:
                # 跳过注释行和空行
                if line.strip() and not line.startswith('#') and not line.startswith('---'):
                    try:
                        # 尝试转换为整数，如果失败则尝试浮点数
                        try:
                            value = int(line.strip())
                        except ValueError:
                            value = float(line.strip())
                        real_parts.append(value)
                    except ValueError:
                        print(f"跳过无效行: {line.strip()}")

        # 读取虚部数据文件
        with open(imag_file, 'r') as f:
            imag_lines = f.readlines()
            imag_parts = []
            for line in imag_lines:
                # 跳过注释行和空行
                if line.strip() and not line.startswith('#') and not line.startswith('---'):
                    try:
                        # 尝试转换为整数，如果失败则尝试浮点数
                        try:
                            value = int(line.strip())
                        except ValueError:
                            value = float(line.strip())
                        imag_parts.append(value)
                    except ValueError:
                        print(f"跳过无效行: {line.strip()}")

        # 确保数据长度一致
        min_length = min(len(real_parts), len(imag_parts))
        real_parts = real_parts[:min_length]
        imag_parts = imag_parts[:min_length]

        if min_length == 0:
            print("错误: 没有读取到有效数据")
            return

        # 打印前10个点用于调试
        print("\n前10个实部点:")
        for i, val in enumerate(real_parts[:10]):
            print(f"[{i}] {val}")

        print("\n前10个虚部点:")
        for i, val in enumerate(imag_parts[:10]):
            print(f"[{i}] {val}")

        # 创建图形
        plt.figure(figsize=(12, 8))

        # 绘制实部
        plt.subplot(211)
        plt.plot(real_parts, 'b-', linewidth=1.2)
        plt.title('FFT Real Part')
        plt.xlabel('Sample Index')
        plt.ylabel('Amplitude')
        plt.grid(True)

        # 绘制虚部
        plt.subplot(212)
        plt.plot(imag_parts, 'r-', linewidth=1.2)
        plt.title('FFT Imaginary Part')
        plt.xlabel('Sample Index')
        plt.ylabel('Amplitude')
        plt.grid(True)

        plt.tight_layout()
        plt.show()

        # 打印数据统计信息
        print("\n数据统计:")
        print(
            f"实部 - 点数: {len(real_parts)}, 最小值: {np.min(real_parts)}, 最大值: {np.max(real_parts)}, 均值: {np.mean(real_parts):.2f}")
        print(
            f"虚部 - 点数: {len(imag_parts)}, 最小值: {np.min(imag_parts)}, 最大值: {np.max(imag_parts)}, 均值: {np.mean(imag_parts):.2f}")
        print("FFT数据处理完成，已绘制实部和虚部波形图")

        # 保存为CSV格式
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        csv_filename = f"fft_data_{timestamp}.csv"

        with open(csv_filename, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['Index', 'Real', 'Imaginary'])  # 标题行

            for i in range(len(real_parts)):
                writer.writerow([i, real_parts[i], imag_parts[i]])

        print(f"已保存CSV格式数据到: {csv_filename}")

    except Exception as e:
        print(f"FFT数据处理错误: {str(e)}")
        import traceback
        traceback.print_exc()  # 打印完整的错误堆栈


# 示例使用
if __name__ == "__main__":
    # 设置文件路径
    real_file = "fpga_real.txt"  # 实部数据文件
    imag_file = "fpga_image.txt"  # 虚部数据文件

    # 检查文件是否存在
    if not os.path.exists(real_file):
        print(f"错误: 文件 {real_file} 不存在")
    elif not os.path.exists(imag_file):
        print(f"错误: 文件 {imag_file} 不存在")
    else:
        # 处理并绘制FFT数据
        process_fft_data(real_file, imag_file)
