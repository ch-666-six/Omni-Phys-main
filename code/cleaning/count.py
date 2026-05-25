import json

def count_jsonl_records(file_list):
    per_file_count = {}
    total = 0

    for file_path in file_list:
        count = 0
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        json.loads(line)
                        count += 1
                    except json.JSONDecodeError:
                        print(f"Warning: 文件 {file_path} 中存在无法解析的 JSON 行：{line[:50]}...")
        except FileNotFoundError:
            print(f"Warning: 文件不存在 -> {file_path}")
            continue

        per_file_count[file_path] = count
        total += count

    return per_file_count, total


# 示例使用
if __name__ == "__main__":
    files = [
        "../../cleaning_data/data/Middle_School_1.jsonl",
        "../../cleaning_data/data/High_School_1.jsonl",
        "../../cleaning_data/data/University_1.jsonl",
    ]

    per_file, total = count_jsonl_records(files)

    print("各文件条数：")
    for k, v in per_file.items():
        print(f"{k}: {v}")

    print("\n总条数：", total)
