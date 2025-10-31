import pandas as pd
import json
import chardet
from datetime import datetime

# 1. 检测并读取文件（编码为GB2312，已确认）
weather_file_path = "/Users/jiangjinxin/Desktop/11.1/南京天气数据.txt"
with open(weather_file_path, "rb") as f:
    raw_data = f.read(10000)
    result = chardet.detect(raw_data)
    file_encoding = result["encoding"]
print(f"使用编码：{file_encoding}（可信度：{result['confidence']:.2f}）")

# 2. 读取文件并处理单引号问题
with open(weather_file_path, "r", encoding=file_encoding, errors="ignore") as f:
    weather_lines = f.readlines()

weather_data = []
weather_error_log = []

# 3. 逐行解析（新增单引号替换逻辑）
for line_num, line in enumerate(weather_lines, 1):
    line = line.strip()
    if not line:
        continue

    # 关键修复：将单引号替换为双引号（解决JSON格式错误）
    # 注意：先替换中文单引号（若有），再替换英文单引号
    line_fixed = line.replace("'", '"').replace('‘', '"').replace('’', '"')

    # 额外修复：移除行末尾可能的多余逗号（如“...S9号线2.4，”→“...S9号线2.4”）
    line_fixed = line_fixed.rstrip(',').strip()

    # 解析修复后的JSON
    try:
        json_data = json.loads(line_fixed)
        weather_result = json_data["result"]  # 提取核心天气数据
    except Exception as e:
        weather_error_log.append(f"第{line_num}行：解析失败，原因：{str(e)}，修复后内容：{line_fixed[:60]}...")
        continue

    # 提取并标准化天气字段（逻辑不变）
    try:
        # 验证日期格式（YYYY-MM-DD）
        weather_date = weather_result["weather_date"]
        datetime.strptime(weather_date, "%Y-%m-%d")

        # 温度转换（去除℃，转为数值）
        day_temp = float(weather_result["day_temp"].replace("℃", ""))
        night_temp = float(weather_result["night_temp"].replace("℃", ""))

        # 整理标准化数据
        standard_row = {
            "日期": weather_date,
            "白天天气": weather_result["day_weather"],
            "夜间天气": weather_result["night_weather"],
            "日最高温（℃）": day_temp,
            "日最低温（℃）": night_temp,
            "白天风向": weather_result["day_wind"],
            "白天风力": weather_result["day_wind_comp"],
            "夜间风向": weather_result["night_wind"],
            "夜间风力": weather_result["night_wind_comp"],
            "白天天气编码": weather_result["day_weather_id"],
            "夜间天气编码": weather_result["night_weather_id"]
        }
        weather_data.append(standard_row)

    except KeyError as e:
        weather_error_log.append(f"第{line_num}行：缺失字段{str(e)}，内容：{line_fixed[:50]}...")
    except ValueError as e:
        weather_error_log.append(f"第{line_num}行：格式错误（温度/日期），原因：{str(e)}，内容：{line_fixed[:50]}...")

# 4. 生成结果并保存
weather_df = pd.DataFrame(weather_data)
print(f"\n✅ 有效天气数据行数：{len(weather_df)}")  # 正常情况下应>0

# 保存Excel（需已安装openpyxl）
output_path = "/Users/jiangjinxin/Desktop/11.1/标准化天气数据.xlsx"
weather_df.to_excel(output_path, index=False, engine="openpyxl")
print(f"📊 数据已保存至：{output_path}")

# 打印前5行核心数据，验证结果
if len(weather_df) > 0:
    print("\n处理后的天气数据（前5行）：")
    print(weather_df[["日期", "白天天气", "日最高温（℃）", "日最低温（℃）"]].head())

# 打印异常日志（若仍有少量失败）
if weather_error_log:
    print(f"\n⚠️  异常数据（共{len(weather_error_log)}条）：")
    for log in weather_error_log[:2]:  # 只打印前2条，避免过长
        print(log)
else:
    print("\n✅ 无任何异常数据！")