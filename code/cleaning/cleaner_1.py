# 格式校验：检查 JSON 是否合法，必填字段（题干、答案、解析）是否缺失。

# 去重：基于“题干+答案”的 MD5 哈希值去除重复题目。

# 长度过滤：剔除题干或解析过短的无效数据。

# 图片存在性校验：自动从 Markdown 格式（![](path)）中提取图片路径，并检查文件是否存在。

import json
import os
import re
import hashlib

class PhysicsDataCleaner:
    def __init__(self, input_file, output_file, project_root, min_q_len=10, min_exp_len=5):
        """
        初始化清洗器
        :param input_file: 原始 JSONL 文件路径
        :param output_file: 清洗后的保存路径
        :param project_root: 项目根目录 (用于解析图片相对路径)
        :param min_q_len: 题干最小长度阈值
        :param min_exp_len: 解析最小长度阈值
        """
        self.input_file = input_file
        self.output_file = output_file
        self.project_root = project_root
        self.min_q_len = min_q_len
        self.min_exp_len = min_exp_len
        
        # 统计计数器
        self.stats = {
            "total": 0,
            "kept": 0,
            "err_json": 0,      # JSON 格式错误
            "err_missing": 0,   # 缺字段
            "err_short": 0,     # 文本太短
            "err_duplicate": 0, # 重复题目
            "err_img_lost": 0   # 图片丢失
        }
        
        # 用于去重的哈希集合
        self.seen_hashes = set()

    def _calculate_hash(self, content):
        """计算内容的 MD5 哈希值"""
        return hashlib.md5(content.encode('utf-8')).hexdigest()

    def _check_images(self, text):
        """
        检查文本中的 Markdown 图片路径是否存在
        返回: (bool 是否通过, list 缺失的图片路径)
        """
        # 正则提取 markdown 图片语法: ![alt](path) 或 ![](path)
        # 你的示例路径是反斜杠 win 风格，需要兼容
        img_pattern = r'!\[.*?\]\((.*?)\)'
        matches = re.findall(img_pattern, text)
        # print(matches)
        
        missing_imgs = []
        
        for img_path in matches:
            # 清洗路径：去除空白，统一路径分隔符
            clean_path = img_path.strip()[3:]    # 去掉../
            print(os.path.join(self.project_root, clean_path))
            # 拼接完整路径
            # 假设你的 json 中路径是 relative path (e.g., ..\images\xxx.jpg)
            # 需要将其结合 project_root 转换为绝对路径检查
            full_path = os.path.normpath(os.path.join(self.project_root, clean_path))

            if not os.path.exists(full_path):
                missing_imgs.append(clean_path)
                
        if missing_imgs:
            return False, missing_imgs
        return True, []

    def process(self):
        print(f"开始处理文件: {self.input_file} ...")
        
        with open(self.input_file, 'r', encoding='utf-8') as f_in, \
             open(self.output_file, 'w', encoding='utf-8') as f_out:
            
            for line in f_in:
                self.stats["total"] += 1
                line = line.strip()
                if not line: continue

                # 1. JSON 格式校验
                try:
                    data = json.loads(line)
                except json.JSONDecodeError:
                    self.stats["err_json"] += 1
                    continue

                # 2. 必填字段校验
                required_fields = ["题干", "答案", "解析"]
                if not all(key in data and data[key] for key in required_fields):
                    self.stats["err_missing"] += 1
                    continue

                # 3. 文本长度过滤
                q_text = data["题干"]
                exp_text = data["解析"]
                if len(q_text) < self.min_q_len or len(exp_text) < self.min_exp_len:
                    self.stats["err_short"] += 1
                    continue

                # 4. 去重 (基于 题干+答案 的哈希)
                # 去除两端空格，避免因排版差异导致的重复
                dedup_content = (q_text.strip() + data["答案"].strip())
                item_hash = self._calculate_hash(dedup_content)
                
                if item_hash in self.seen_hashes:
                    self.stats["err_duplicate"] += 1
                    continue
                self.seen_hashes.add(item_hash)

                # 5. 图片存在性校验 (仅当 '是否有图' 为 1 或 true 时检查)
                # 注意：有些数据里可能是数字 1，有些是字符串 "1"
                has_img_flag = str(data.get("是否有图", "0")) in ["1", "true", "True"]
                
                if has_img_flag:
                    # 检查题干中的图片
                    is_valid, missing = self._check_images(q_text)
                    if not is_valid:
                        # 这里可以选择仅记录日志但不删除，或者直接删除
                        # 为了高质量数据集，建议直接剔除缺图数据
                        self.stats["err_img_lost"] += 1
                        # print(f"[警告] ID {self.stats['total']} 缺失图片: {missing}") # 调试用
                        continue

                # 所有检查通过，写入结果文件
                f_out.write(json.dumps(data, ensure_ascii=False) + "\n")
                self.stats["kept"] += 1

        self._print_report()

    def _print_report(self):
        print("-" * 40)
        print("清洗完成！统计报告如下：")
        print("-" * 40)
        print(f"原始数据总量 : {self.stats['total']}")
        print(f"保留高质量数据: {self.stats['kept']}")
        print(f"剔除率       : {100 * (1 - self.stats['kept']/self.stats['total'] or 1):.2f}%")
        print("-" * 40)
        print("剔除详情：")
        print(f"  - JSON 格式错误 : {self.stats['err_json']}")
        print(f"  - 字段缺失      : {self.stats['err_missing']}")
        print(f"  - 文本过短      : {self.stats['err_short']}")
        print(f"  - 重复题目      : {self.stats['err_duplicate']}")
        print(f"  - 图片文件缺失  : {self.stats['err_img_lost']}")
        print("-" * 40)
        print(f"结果已保存至: {self.output_file}")

# --- 使用示例 ---
if __name__ == "__main__":
    # 配置路径
    # 假设你的 python 脚本和 json 文件在同一个文件夹，图片在上一级的 images 文件夹
    
    # 你的原始数据文件
    INPUT_FILE = "../../output/data_cleaning/High_School_0.jsonl" 
    
    # 清洗后的输出文件
    OUTPUT_FILE = "../../output/data_cleaning/High_School_1.jsonl"
    
    # 项目根路径：用于解决 json 中 "..\images\xx.jpg" 这种相对路径
    # 如果 json 中的 ".." 是指相对于 json 文件的上一级，这里请填 json 文件所在的目录
    # 比如你的 json 在 /data/json/raw.jsonl，图片在 /data/images/
    # 那么 project_root 应该是 /data/json/ 
    PROJECT_ROOT = "../../output"

    # 实例化并运行
    cleaner = PhysicsDataCleaner(
        input_file=INPUT_FILE, 
        output_file=OUTPUT_FILE, 
        project_root=PROJECT_ROOT
    )
    
    # 确保你有一个测试文件，否则会报错
    if os.path.exists(INPUT_FILE):
        cleaner.process()
    else:
        print(f"错误：找不到输入文件 {INPUT_FILE}，请先创建该文件或修改路径。")