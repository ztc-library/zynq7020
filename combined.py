def merge_files(file1_path, file2_path, output_path):
    # 读取第一个文件
    with open(file1_path, 'r') as f1:
        data1 = [line.strip() for line in f1.readlines()]

    # 读取第二个文件
    with open(file2_path, 'r') as f2:
        data2 = [line.strip() for line in f2.readlines()]

    # 确保两个文件都有1024行数据
    if len(data1) != 1024 or len(data2) != 1024:
        print(f"警告: 文件行数不是1024。file1: {len(data1)}, file2: {len(data2)}")

    # 合并数据
    merged_data = []
    for i in range(min(len(data1), len(data2))):
        # 确保每行数据都是4个字符，不足的补零
        line1 = data1[i].zfill(4)
        line2 = data2[i].zfill(4)
        merged_line = line1 + line2
        merged_data.append(merged_line)

    # 写入输出文件
    with open(output_path, 'w') as out_file:
        for line in merged_data:
            out_file.write(line + '\n')

    print(f"合并完成，共生成{len(merged_data)}行数据")


# 使用示例
if __name__ == "__main__":
    file1 = "signal_r_sin1.txt"
    file2 = "signal_i_sin1.txt"
    output = "merged_signal.txt"

    merge_files(file1, file2, output)
