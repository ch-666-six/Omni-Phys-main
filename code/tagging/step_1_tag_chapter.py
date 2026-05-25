import json
import requests
import time
from typing import Dict, List, Optional

class PhysicsQuestionTagger:
    def __init__(self, api_key: str, base_url: str = "https://api.deepseek.com/v1"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        # 定义分类体系
        self.category_structure = {
            "声": ["声现象"],
            "光": ["光现象", "透镜及其应用"],
            "力": ["机械运动", "质量与密度", "力", "弹力", "重力", "运动和力", 
                  "压强", "浮力", "简单机械", "功和机械能"],
            "热": ["物态变化", "热和能", "能源与可持续发展"],
            "电": ["电路", "欧姆定律", "电功率", "电与磁"]
        }
        
        # 构建所有章节的列表
        self.all_chapters = []
        for main_category, chapters in self.category_structure.items():
            self.all_chapters.extend(chapters)

    def call_deepseek_api(self, prompt: str, max_tokens: int = 100) -> str:
        """调用DeepSeek API"""
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": max_tokens,
            "temperature": 0.1  # 低温度以获得更确定性的输出
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"].strip()
        except Exception as e:
            print(f"API调用错误: {e}")
            return ""

    def classify_main_category(self, question: str) -> str:
        """对题目进行一级分类（声、光、力、热、电）"""
        prompt = f"""请将以下物理题目分类到【声、光、力、热、电】中的一个类别：
        
题目：{question}

请只输出类别名称，不要输出其他任何内容。可选类别：声、光、力、热、电。"""

        result = self.call_deepseek_api(prompt, 10)
        return result if result in ["声", "光", "力", "热", "电"] else "未知"

    def classify_sub_category(self, question: str, main_category: str) -> str:
        """对题目进行二级分类（具体章节）"""
        if main_category not in self.category_structure:
            return "未知"
            
        available_chapters = self.category_structure[main_category]
        chapters_str = "、".join(available_chapters)
        
        prompt = f"""请将以下物理题目分类到{main_category}板块的具体章节中：
        
题目：{question}

可选章节：{chapters_str}

请只输出章节名称，不要输出其他任何内容。"""

        result = self.call_deepseek_api(prompt, 20)
        return result if result in available_chapters else "未知"

    def tag_question(self, question: str) -> Dict[str, str]:
        """对单个题目进行打标"""
        if not question.strip():
            return {"chapter_tag_1": "未知", "chapter_tag_2": "未知"}
        
        # 一级分类
        main_category = self.classify_main_category(question)
        
        # 二级分类
        if main_category != "未知":
            sub_category = self.classify_sub_category(question, main_category)
        else:
            sub_category = "未知"
            
        return {
            "chapter_tag_1": main_category,
            "chapter_tag_2": sub_category
        }

    def process_jsonl_file(self, input_file: str, output_file: str, 
                          start_idx: int = 0, end_idx: Optional[int] = None,
                          delay: float = 1.0):
        """处理JSONL文件
        
        Args:
            input_file: 输入文件路径
            output_file: 输出文件路径
            start_idx: 起始索引（从0开始）
            end_idx: 结束索引（包含），如果为None则处理到文件末尾
            delay: API请求间隔（秒）
        """
        processed_count = 0
        error_count = 0
        skipped_count = 0
        total_count = 0
        
        with open(input_file, 'r', encoding='utf-8') as infile, \
             open(output_file, 'a+', encoding='utf-8') as outfile:
            
            for line_num, line in enumerate(infile):
                if not line.strip():
                    continue
                    
                total_count += 1
                
                # 跳过start_idx之前的行
                if line_num < start_idx:
                    skipped_count += 1
                    continue
                    
                # 如果指定了end_idx且当前行号超过end_idx，则停止处理
                if end_idx is not None and line_num > end_idx:
                    print(f"达到结束索引 {end_idx}，停止处理")
                    break
                
                try:
                    # 解析JSON行
                    data = json.loads(line.strip())
                    question = data.get("题干", "").strip()
                    
                    if not question:
                        print(f"警告: 第{line_num + 1}行没有题干内容")
                        # 仍然写入原始数据，但标记为未知
                        data.update({"chapter_tag_1": "未知", "chapter_tag_2": "未知"})
                        outfile.write(json.dumps(data, ensure_ascii=False) + '\n')
                        outfile.flush()
                        processed_count += 1
                        continue
                    
                    # 进行打标
                    current_idx = line_num + 1  # 转换为1-based索引用于显示
                    print(f"正在处理第{current_idx}个题目...")
                    tags = self.tag_question(question)
                    
                    # 合并结果
                    data.update(tags)
                    
                    # 写入输出文件
                    outfile.write(json.dumps(data, ensure_ascii=False) + '\n')
                    outfile.flush()
                    
                    # print('=='*50)
                    print(f"完成[{current_idx}],题干为:{question}, \n 一级分类={tags['chapter_tag_1']}, 二级分类={tags['chapter_tag_2']}")
                    print('=='*50)

                    processed_count += 1
                    
                    # 添加延迟以避免API限制
                    if delay > 0:
                        time.sleep(delay)
                        
                except json.JSONDecodeError as e:
                    print(f"第{line_num + 1}行JSON解析错误: {e}")
                    error_count += 1
                except Exception as e:
                    print(f"第{line_num + 1}行处理错误: {e}")
                    error_count += 1
        
        print(f"\n处理完成!")
        print(f"总行数: {total_count}")
        print(f"跳过行数: {skipped_count}")
        print(f"成功处理: {processed_count} 个题目")
        print(f"错误数量: {error_count}")
        
        if end_idx is not None and line_num < end_idx:
            print(f"注意: 文件只有{total_count}行，但指定的结束索引为{end_idx}")

def main():
    # 配置参数
    API_KEY = "sk-f462a6a7789348e9bd04415074c44e06"  # 替换为你的API密钥
    INPUT_FILE = "../../output/上海市试卷/merged_output.jsonl"  # 输入文件路径
    OUTPUT_FILE = "../../output/上海市试卷/tagged_chapter_1.jsonl"  # 输出文件路径
    
    # 处理范围控制
    START_IDX = 0     # 起始索引（从0开始）
    END_IDX = None      # 结束索引（包含），设为None则处理到文件末尾
    
    DELAY_BETWEEN_REQUESTS = 1.0  # API请求间隔（秒）
    
    # 创建打标器实例
    tagger = PhysicsQuestionTagger(api_key=API_KEY)
    
    # 处理文件
    tagger.process_jsonl_file(
        input_file=INPUT_FILE,
        output_file=OUTPUT_FILE,
        start_idx=START_IDX,
        end_idx=END_IDX,
        delay=DELAY_BETWEEN_REQUESTS
    )

# 新增函数：继续处理（从上次停止的地方开始）
def continue_processing(input_file: str, output_file: str, start_from: int, 
                       api_key: str, end_idx: Optional[int] = None, delay: float = 1.0):
    """从指定位置继续处理文件
    
    Args:
        input_file: 输入文件路径
        output_file: 输出文件路径（已存在的文件会被覆盖）
        start_from: 从第几行开始处理（0-based索引）
        api_key: API密钥
        end_idx: 结束索引
        delay: API请求间隔
    """
    tagger = PhysicsQuestionTagger(api_key=api_key)
    tagger.process_jsonl_file(
        input_file=input_file,
        output_file=output_file,
        start_idx=start_from,
        end_idx=end_idx,
        delay=delay
    )

# 新增函数：分批处理
def batch_processing(input_file: str, output_file: str, api_key: str,
                    batch_size: int = 100, delay: float = 1.0):
    """分批处理大文件，每批处理一定数量的题目
    
    Args:
        input_file: 输入文件路径
        output_file: 输出文件路径
        api_key: API密钥
        batch_size: 每批处理的题目数量
        delay: API请求间隔
    """
    # 先计算总行数
    total_lines = 0
    with open(input_file, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                total_lines += 1
    
    print(f"文件总行数: {total_lines}")
    
    # 分批处理
    tagger = PhysicsQuestionTagger(api_key=api_key)
    
    for batch_num, start_idx in enumerate(range(0, total_lines, batch_size)):
        end_idx = min(start_idx + batch_size - 1, total_lines - 1)
        
        batch_output_file = f"{output_file}.batch_{batch_num + 1}.jsonl"
        
        print(f"\n开始处理第{batch_num + 1}批: 行{start_idx}-{end_idx}")
        
        tagger.process_jsonl_file(
            input_file=input_file,
            output_file=batch_output_file,
            start_idx=start_idx,
            end_idx=end_idx,
            delay=delay
        )
        
        print(f"第{batch_num + 1}批处理完成，结果保存在: {batch_output_file}")

if __name__ == "__main__":
    main()
    
    # 如果需要继续处理，可以取消注释下面的代码
    # API_KEY = "your_deepseek_api_key_here"
    # continue_processing(
    #     input_file="physics_questions.jsonl",
    #     output_file="physics_questions_tagged_continue.jsonl",
    #     start_from=50,  # 从第51行开始（0-based索引）
    #     api_key=API_KEY,
    #     end_idx=200
    # )
    
    # 如果需要分批处理，可以取消注释下面的代码
    # batch_processing(
    #     input_file="physics_questions.jsonl",
    #     output_file="physics_questions_tagged",
    #     api_key=API_KEY,
    #     batch_size=50
    # )