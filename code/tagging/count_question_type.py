import json
from collections import Counter

def simple_count_question_types(jsonl_file_path):
    """简化版的题型统计函数"""
    question_types = []
    
    with open(jsonl_file_path, 'r', encoding='utf-8') as file:
        for line in file:
            line = line.strip()
            if line:
                try:
                    data = json.loads(line)
                    if '题型' in data:
                        question_types.append(data['题型'])
                except json.JSONDecodeError:
                    continue
    
    # 统计
    counter = Counter(question_types)
    
    print("题型统计:")
    for q_type, count in counter.most_common():
        print(f"{q_type}: {count}次")
    
    return counter

# 使用简化版
result = simple_count_question_types("../../output/上海市试卷/merged_output.jsonl")