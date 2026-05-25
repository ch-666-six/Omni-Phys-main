import os
import json

def filter_jsonl(input_dir, output_file):
    with open(output_file, "a+", encoding="utf-8") as out_f:
        pass

    # 遍历目录下所有文件
    for root, _, files in os.walk(input_dir):
        for fname in files:
            if fname.endswith(".jsonl"):
                file_path = os.path.join(root, fname)
                print(f"正在读取：{file_path}")

                # 读取 jsonl 文件
                with open(file_path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            obj = json.loads(line)
                        except json.JSONDecodeError:
                            print(f"⚠️ 跳过无法解析的行：{file_path}")
                            continue

                        # 判断是否有图字段
                        if obj.get("是否有图") == 1:
                            new_obj = obj
                            new_obj['source_file_root'] = fname
                            with open(output_file, "a", encoding="utf-8") as out_f:
                                out_f.write(json.dumps(new_obj, ensure_ascii=False) + "\n")

    print(f"\n🎉 筛选完成！结果已写入：{output_file}")

if __name__ == "__main__":
    filter_jsonl("../../output/大学物理数据", "../../output/data_cleaning/University_0.jsonl")
