import pandas as pd
import json
import argparse
from pathlib import Path
import numpy as np

def convert_to_serializable(obj):
    """将不可序列化的对象转换为可序列化的类型"""
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.bool_):
        return bool(obj)
    return obj

def extract_responses(generations):
    """从generations中提取responses"""
    if not generations:
        return []
    
    # 如果generations是字符串，尝试解析JSON
    if isinstance(generations, str):
        try:
            generations = json.loads(generations)
        except:
            return []
    
    # 确保generations是列表
    if not isinstance(generations, list):
        return []
    
    # 从第一个generation中提取responses
    if generations and isinstance(generations[0], dict):
        responses = generations[0].get('responses', [])
        if isinstance(responses, list) and len(responses) > 0:
            # 如果responses是列表且不为空，返回responses
            return responses
        elif isinstance(responses, str):
            # 如果responses是字符串，将其作为单个回答返回
            return [responses]
    
    return []

def convert_parquet_to_generations(input_file: str, output_file: str):
    """
    将parquet文件转换为简单的generations格式
    
    Args:
        input_file: parquet文件路径
        output_file: 输出的jsonl文件路径
    """
    print(f"Reading parquet file: {input_file}")
    df = pd.read_parquet(input_file)
    
    # 打印列名和第一行数据，帮助调试
    print("Columns in the parquet file:", df.columns.tolist())
    first_row = df.iloc[0].to_dict()
    print("\nFirst row sample:")
    for k, v in first_row.items():
        print(f"{k}: {type(v)}")
        if isinstance(v, (list, dict)):
            print(f"Content: {v}")
    
    # 确保输出目录存在
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    print("\nConverting to simple format...")
    with open(output_file, 'w', encoding='utf-8') as f:
        for idx, row in df.iterrows():
            # 将每一行数据转换为可序列化的字典
            row_dict = {k: convert_to_serializable(v) for k, v in row.to_dict().items()}
            
            # 提取prompt内容
            prompt = ""
            if 'prompt' in row_dict:
                if isinstance(row_dict['prompt'], list):
                    # 如果prompt是列表，获取第一个元素的content
                    if row_dict['prompt'] and isinstance(row_dict['prompt'][0], dict):
                        prompt = row_dict['prompt'][0].get('content', '')
                else:
                    # 如果prompt不是列表，直接使用
                    prompt = str(row_dict['prompt'])
            
            # 提取responses
            # generations = extract_responses(row_dict.get('responses', []))
            generations = row_dict.get('responses', [])
            print('len(generations):', len(generations))
            
            if idx == 0:  # 打印第一条数据的处理结果，帮助调试
                print("\nFirst entry processing result:")
                print(f"Original generations: {row_dict.get('responses', [])}")
                print(f"Extracted generations: {generations}")
            
            # 构造简化的格式
            simple_entry = {
                "id": f"aime_{idx}",
                "prompt": prompt,
                "generations": generations
            }
            
            f.write(json.dumps(simple_entry, ensure_ascii=False) + '\n')
    
    print(f"\nConversion completed. Output file: {output_file}")

def main():
    parser = argparse.ArgumentParser(description='Convert parquet file to simple generations format')
    parser.add_argument('--input', required=True, help='Input parquet file path')
    parser.add_argument('--output', required=True, help='Output jsonl file path')
    
    args = parser.parse_args()
    convert_parquet_to_generations(args.input, args.output)

if __name__ == '__main__':
    main()