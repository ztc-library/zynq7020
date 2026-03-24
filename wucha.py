import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('TkAgg')  # 使用 TkAgg 后端

# 配置参数
N = 512                 # FFT点数
fs = 1024               # 采样率

# 加载MATLAB结果
matlab_real = np.loadtxt('matlab_real.txt')  # MATLAB实部
matlab_imag = np.loadtxt('matlab_image.txt')  # MATLAB虚部

# 加载FPGA结果
fpga_real = np.loadtxt('fpga_real.txt')      # FPGA实部
fpga_imag = np.loadtxt('fpga_image.txt')      # FPGA虚部

# 确保数据长度为512点
if len(matlab_real) != N:
    print(f"警告: MATLAB实部数据长度 {len(matlab_real)} != {N}，将截断/填充")
    matlab_real = matlab_real[:N] if len(matlab_real) > N else np.pad(matlab_real, (0, N-len(matlab_real)), 'constant')
if len(matlab_imag) != N:
    print(f"警告: MATLAB虚部数据长度 {len(matlab_imag)} != {N}，将截断/填充")
    matlab_imag = matlab_imag[:N] if len(matlab_imag) > N else np.pad(matlab_imag, (0, N-len(matlab_imag)), 'constant')
if len(fpga_real) != N:
    print(f"警告: FPGA实部数据长度 {len(fpga_real)} != {N}，将截断/填充")
    fpga_real = fpga_real[:N] if len(fpga_real) > N else np.pad(fpga_real, (0, N-len(fpga_real)), 'constant')
if len(fpga_imag) != N:
    print(f"警告: FPGA虚部数据长度 {len(fpga_imag)} != {N}，将截断/填充")
    fpga_imag = fpga_imag[:N] if len(fpga_imag) > N else np.pad(fpga_imag, (0, N-len(fpga_imag)), 'constant')

# 创建索引向量
index = np.arange(N)

# 创建对比图
plt.figure(figsize=(15, 10))

# 1. 实部对比
plt.subplot(2, 1, 1)
plt.plot(index, matlab_real, 'b-', linewidth=2.0, label='MATLAB Real')
plt.plot(index, fpga_real, 'r--', linewidth=1.5, alpha=0.8, label='FPGA Real')
plt.title('FFT Real Part Comparison ', fontsize=14)
plt.xlabel('Sample Index', fontsize=12)
plt.ylabel('Amplitude', fontsize=12)
plt.grid(True, linestyle='--', alpha=0.6)
plt.legend()
plt.xlim(0, N-1)

# 添加数据点标记
plt.scatter(index, matlab_real, s=20, c='blue', alpha=0.5)
plt.scatter(index, fpga_real, s=20, c='red', alpha=0.5)

# 2. 虚部对比
plt.subplot(2, 1, 2)
plt.plot(index, matlab_imag, 'b-', linewidth=2.0, label='MATLAB Imag')
plt.plot(index, fpga_imag, 'r--', linewidth=1.5, alpha=0.8, label='FPGA Imag')
plt.title('FFT Imaginary Part Comparison ', fontsize=14)
plt.xlabel('Sample Index', fontsize=12)
plt.ylabel('Amplitude', fontsize=12)
plt.grid(True, linestyle='--', alpha=0.6)
plt.legend()
plt.xlim(0, N-1)

# 添加数据点标记
plt.scatter(index, matlab_imag, s=20, c='blue', alpha=0.5)
plt.scatter(index, fpga_imag, s=20, c='red', alpha=0.5)

plt.tight_layout()
plt.savefig('fft_real_imag_comparison.png', dpi=300, bbox_inches='tight')
plt.show()

# 计算实部和虚部的差异
real_diff = matlab_real - fpga_real
imag_diff = matlab_imag - fpga_imag

# 计算统计指标
real_max_error = np.max(np.abs(real_diff))
real_mean_error = np.mean(np.abs(real_diff))
real_rmse = np.sqrt(np.mean(real_diff**2))

imag_max_error = np.max(np.abs(imag_diff))
imag_mean_error = np.mean(np.abs(imag_diff))
imag_rmse = np.sqrt(np.mean(imag_diff**2))

# 打印统计结果
print("="*70)
print("FFT Real and Imaginary Part Comparison Analysis Report")
print("="*70)
print(f"FFT Points: {N}")
print(f"Sampling Rate: {fs} Hz")
print("-"*70)
print("Real Part Differences:")
print(f"  Max Absolute Error: {real_max_error:.6f}")
print(f"  Mean Absolute Error: {real_mean_error:.6f}")
print(f"  Root Mean Square Error (RMSE): {real_rmse:.6f}")
print("-"*70)
print("Imaginary Part Differences:")
print(f"  Max Absolute Error: {imag_max_error:.6f}")
print(f"  Mean Absolute Error: {imag_mean_error:.6f}")
print(f"  Root Mean Square Error (RMSE): {imag_rmse:.6f}")
print("="*70)

# 保存差异数据
np.savetxt('real_differences.txt', real_diff, fmt='%.8f',
           header='Index | MATLAB Real | FPGA Real | Difference')
np.savetxt('imag_differences.txt', imag_diff, fmt='%.8f',
           header='Index | MATLAB Imag | FPGA Imag | Difference')
