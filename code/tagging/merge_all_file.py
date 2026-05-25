import os
import json

# 指定要读取的文件夹路径
input_dir = "../../output/上海市试卷"  # 可修改为你实际的路径
output_file = "../../output/上海市试卷/merged_output.jsonl"

with open(output_file, "w", encoding="utf-8") as out_f:
    # 遍历目录下的所有文件
    for filename in os.listdir(input_dir):
        if filename.endswith(".jsonl"):
            file_path = os.path.join(input_dir, filename)
            with open(file_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        obj = json.loads(line)
                        # 添加来源文件字段
                        obj["source_file"] = filename
                        # 写入输出文件
                        out_f.write(json.dumps(obj, ensure_ascii=False) + "\n")
                    except json.JSONDecodeError:
                        print(f"跳过无法解析的行：{line}，来源文件：{filename}")

print(f"合并完成，输出文件：{output_file}")
