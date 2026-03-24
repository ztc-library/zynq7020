import re
import os


def read_data_from_file(filename):
    """
    从文本文件中读取数据，支持多种格式：
    - 十六进制字符串（带或不带0x前缀）
    - 逗号分隔或空格分隔
    - 支持C语言数组格式（带大括号）
    """
    with open(filename, 'r') as f:
        content = f.read()

    # 使用正则表达式提取所有十六进制数字
    hex_values = re.findall(r'0x([0-9a-fA-F]+)|([0-9a-fA-F]{8})', content)

    # 处理匹配结果
    data = []
    for match in hex_values:
        # 匹配可能是 (0x开头, 空) 或 (空, 8字符十六进制)
        hex_str = match[0] if match[0] else match[1]
        if hex_str:
            try:
                # 转换为32位整数
                data.append(int(hex_str, 16))
            except ValueError:
                continue

    if len(data) < 1024:
        print(f"警告: 文件只包含 {len(data)} 个数据，需要1024个")
    elif len(data) > 1024:
        print(f"警告: 文件包含 {len(data)} 个数据，只取前1024个")
        data = data[:1024]

    return data


def format_array(data, array_name):
    """
    格式化数据为C语言数组声明
    """
    output = f"const u32 {array_name}[1024] = {{\n"

    # 将1024个数据分为4组
    for group in range(4):
        output += f"    // Group {group + 1}\n"
        start = group * 256
        end = start + 256

        # 每组分为64行，每行4个数据
        for i in range(start, end, 4):
            line_values = data[i:i + 4]
            hex_line = ", ".join(f"0x{val:08x}" for val in line_values)
            output += f"    {hex_line},\n"

    output += "};\n"
    return output


def process_files(real_file, imag_file, output_file=None):
    """
    处理实部和虚部数据文件
    """
    # 读取数据
    real_data = read_data_from_file(real_file)
    imag_data = read_data_from_file(imag_file)

    # 格式化输出
    real_output = format_array(real_data, "fft_real_data")
    imag_output = format_array(imag_data, "fft_imag_data")

    full_output = real_output + "\n\n" + imag_output

    # 输出到文件或控制台
    if output_file:
        with open(output_file, 'w') as f:
            f.write(full_output)
        print(f"成功生成输出文件: {output_file}")
    else:
        print(full_output)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='FFT数据格式转换工具')
    parser.add_argument('--real', required=True, help='实部数据文件路径')
    parser.add_argument('--imag', required=True, help='虚部数据文件路径')
    parser.add_argument('--output', help='输出文件路径（可选）')

    args = parser.parse_args()

    # 检查文件是否存在
    if not os.path.exists(args.real):
        print(f"错误: 实部文件不存在 - {args.real}")
        exit(1)

    if not os.path.exists(args.imag):
        print(f"错误: 虚部文件不存在 - {args.imag}")
        exit(1)

    process_files(args.real, args.imag, args.output)
