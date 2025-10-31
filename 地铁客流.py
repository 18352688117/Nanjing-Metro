import requests
import json
import time
import random


def crawl(url, file_handle):
    # 准备多个备用的User-Agent
    user_agents = [
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Safari/605.1.15',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/115.0'
    ]

    headers = {
        'User-Agent': random.choice(user_agents),
        'Cookie': 'SCF=Av4p-Q-TlQiDGxYTzR1C2QKK9Tbo_uhp2y7Va6DpjuAN_EZWVnUC8FXS8K6aBEXiCxodXxzlxDeyMYWW9yaaue4.; SUB=_2A25EBeY1DeRhGeFG71YX8SjOyD2IHXVne2f9rDV8PUNbmtAbLUTxkW9NeWh22R-rNs_wtrWfEbQMLkFM7uiQdof8; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9WFaXrj3IA6iHINqB-5v9nO85NHD95QN1hBXSo2ceoepWs4Dqc_xi--Ri-zpiKnci--ciKLhi-8hi--Ri-zpiKnci--NiK.NiK.Ri--NiK.NiK.Ri--Xi-zRiKy2i--4iK.fi-isi--NiK.NiK.Ri--NiK.NiK.R; _s_tentry=weibo.com; Apache=4911554380872.544.1761711782466; SINAGLOBAL=4911554380872.544.1761711782466; ULV=1761711782468:1:1:1:4911554380872.544.1761711782466:',
        'Referer': 'https://weibo.com/',
        'X-Requested-With': 'XMLHttpRequest'
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        print(f'HTTP状态码: {response.status_code}')

        # 确保使用UTF-8编码
        response.encoding = 'utf-8'

        if response.status_code == 403:
            print("访问被拒绝，可能是Cookie失效")
            return False
        elif response.status_code == 200:
            j_data = json.loads(response.text)

            # 检查是否有数据
            if not j_data['data']['list']:
                print("没有更多数据，爬取结束")
                return False

            for item in j_data['data']['list']:
                # 确保文本是UTF-8编码
                text = item['text_raw']
                # 将文本编码为字节，然后解码为UTF-8，确保编码正确
                try:
                    text = text.encode('utf-8').decode('utf-8')
                except (UnicodeEncodeError, UnicodeDecodeError) as e:
                    print(f"编码错误: {e}")
                    # 如果编码失败，使用错误处理
                    text = text.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')

                file_handle.write(f"{text}\n")

            print(f"成功爬取 {len(j_data['data']['list'])} 条微博")
            return True
        else:
            print(f"请求失败，状态码: {response.status_code}")
            return False

    except Exception as e:
        print(f"请求过程中发生错误: {e}")
        return False


# 使用with语句安全地操作文件，确保使用UTF-8编码
try:
    with open('./南京地铁线路每日客流.txt', 'w', encoding='utf-8') as f:
        for page in range(1, 1000):
            print(f"正在爬取第 {page} 页...")
            url = f"https://weibo.com/ajax/statuses/searchProfile?uid=2638276292&page={page}&q=%E6%98%A8%E6%97%A5%E5%AE%A2%E6%B5%81"

            # 如果爬取失败，停止循环
            if not crawl(url, f):
                break

            # 随机延迟，避免请求过于频繁
            time.sleep(random.uniform(1, 3))

    print("爬取任务完成")
except Exception as e:
    print(f"文件操作错误: {e}")