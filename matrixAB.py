import numpy as np
import struct


def float_to_bin32(f):
    """将浮点数转换为32位二进制表示"""
    # 使用struct将浮点数打包为字节，然后转换为二进制字符串
    packed = struct.pack('!f', f)
    integers = [c for c in packed]
    binaries = [bin(i)[2:].rjust(8, '0') for i in integers]
    return ''.join(binaries)


def float_to_hex32(f):
    """将浮点数转换为32位十六进制表示"""
    # 使用struct将浮点数打包为字节，然后转换为十六进制字符串
    packed = struct.pack('!f', f)
    return ''.join(f'{b:02x}' for b in packed)


def matrix_multiply_float():
    # 定义两个矩阵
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

    # 转换为numpy数组
    A = np.array(matrix1)
    B = np.array(matrix2)

    # 矩阵乘法
    C = np.dot(A, B)

    # 打印结果
    print("矩阵 A:")
    print(A)
    print("\n矩阵 B:")
    print(B)
    print("\n矩阵乘法结果 A × B:")
    print(C)

    # 打印每个元素的浮点表示
    print("\n详细结果（浮点数格式）:")
    for i in range(4):
        for j in range(4):
            print(f"C[{i}][{j}] = {C[i][j]:.1f}")

    # 将结果保存到文件
    with open("matrix_result.txt", "w") as f:
        f.write("矩阵乘法结果 A × B:\n")
        for i in range(4):
            for j in range(4):
                # 转换为32位二进制和十六进制
                bin_rep = float_to_bin32(C[i][j])
                hex_rep = float_to_hex32(C[i][j])

                # 写入文件
                f.write(f"C[{i}][{j}] = {C[i][j]:.6f}\n")
                f.write(f"  二进制: {bin_rep}\n")
                f.write(f"  十六进制: 0x{hex_rep}\n\n")

                # 同时在控制台输出
                print(f"C[{i}][{j}] = {C[i][j]:.6f}")
                print(f"  二进制: {bin_rep}")
                print(f"  十六进制: 0x{hex_rep}\n")

    # 创建一个只包含十六进制值的文件，便于Verilog测试使用
    with open("hex_values.txt", "w") as f:
        for i in range(4):
            for j in range(4):
                hex_rep = float_to_hex32(C[i][j])
                f.write(f"{hex_rep}\n")

    # 验证结果（在函数内部进行）
    print("\n验证（每行元素的和）:")
    for i in range(4):
        row_sum = sum(matrix1[i])
        print(f"第{i}行的和: {row_sum} = {C[i][0]}")

    print("\n结果已保存到 matrix_result.txt 和 hex_values.txt 文件中")

    return C


if __name__ == "__main__":
    result = matrix_multiply_float()
