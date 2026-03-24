import struct


def binary_to_float(binary_str):
    # 确保二进制字符串长度为32位
    if len(binary_str) != 32:
        raise ValueError("输入必须是32位二进制字符串")

    # 将二进制字符串转换为字节
    # 先将二进制字符串每8位分组，然后转换为整数，最后转换为字节
    bytes_data = bytes([int(binary_str[i:i + 8], 2) for i in range(0, 32, 8)])

    # 使用struct模块将字节解释为浮点数
    return struct.unpack('!f', bytes_data)[0]


# 测试您提供的例子
binary_str = "01000000000000000000000000000000"
result = binary_to_float(binary_str)
print(f"二进制: {binary_str}")
print(f"转换为浮点数: {result}")

# 验证这个值是否接近 -1.1
print(f"与 -1.1 的差异: {abs(result - (-1.1))}")
