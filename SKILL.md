     1|# amap-nearby
     2|
     3|- **name**: amap-nearby
     4|- **category**: leisure
     5|- **tags**: amap, 高德, restaurant, nearby, food, china, 餐厅, 美食
     6|- **description**: 基于高德地图API的中国附近餐厅搜索与智能推荐。支持中文地址、坐标输入，返回附近餐饮POI（含评分、人均消费、菜系、距离），供AI根据用户口味和预算做推荐。
     7|
     8|## 概述 / Overview
     9|
    10|本技能使用高德地图（Amap）API，根据用户提供的地址或坐标，搜索附近的餐饮店铺。返回结果包含餐厅名称、菜系、距离、人均消费、评分、地址和电话等信息，方便AI为用户做智能推荐。
    11|
    12|## 使用方法 / Usage
    13|
    14|### 脚本路径
    15|```
    16|~/.hermes/skills/leisure/amap-nearby/scripts/amap_nearby.py
    17|```
    18|
    19|### 环境变量
    20|- `AMAP_API_KEY` — 高德地图Web服务API Key（可选，已内置默认key）
    21|
    22|### 参数说明 / Parameters
    23|
    24|| 参数 | 说明 | 默认值 |
    25||------|------|--------|
    26|| `--address` | 中文地址，自动地理编码 | — |
    27|| `--lat` / `--lon` | 直接传入纬度/经度坐标 | — |
    28|| `--city` | 城市名称（辅助地理编码） | — |
    29|| `--types` | POI类型代码 | `050000`（餐饮服务） |
    30|| `--radius` | 搜索半径（米） | `1500` |
    31|| `--limit` | 最大返回数量 | `20` |
    32|| `--sort` | 排序方式：distance, rating, cost | `distance` |
    33|| `--cuisine` | 菜系关键词过滤（如 火锅、日料、川菜） | — |
    34|| `--max-price` | 人均消费上限（元） | — |
    35|| `--min-rating` | 最低评分过滤 | — |
    36|| `--json` | 以JSON格式输出 | false |
    37|
    38|### 示例 / Examples
    39|
    40|**按地址搜索附近餐厅：**
    41|```bash
    42|python3 scripts/amap_nearby.py --address "北京市朝阳区望京SOHO"
    43|```
    44|
    45|**按坐标搜索，筛选火锅，人均100以内：**
    46|```bash
    47|python3 scripts/amap_nearby.py --lat 39.9042 --lon 116.4074 --cuisine 火锅 --max-price 100
    48|```
    49|
    50|**JSON输出用于程序处理：**
    51|```bash
    52|python3 scripts/amap_nearby.py --address "上海市静安寺" --city 上海 --json --limit 10
    53|```
    54|
    55|**按评分排序，最低4分：**
    56|```bash
    57|python3 scripts/amap_nearby.py --address "深圳南山科技园" --sort rating --min-rating 4
    58|```
    59|
    60|## AI Agent 工作流 / Workflow
    61|
    62|1. **获取位置**：用户提供中文地址或经纬度坐标。如果用户只说了模糊位置（如"我在望京"），agent应补全为合理地址。
    63|
    64|2. **搜索附近餐厅**：Agent调用脚本，使用 `--json` 获取结构化结果：
    65|   ```bash
    66|   python3 ~/.hermes/skills/leisure/amap-nearby/scripts/amap_nearby.py \
    67|     --address "用户地址" --json --limit 20
    68|   ```
    69|
    70|3. **了解偏好**：如果用户未说明，Agent应询问：
    71|   - 想吃什么菜系？（川菜、日料、火锅、西餐等）
    72|   - 预算大概多少？（人均）
    73|   - 距离偏好？（走路可达 vs 打车范围）
    74|
    75|4. **筛选推荐**：Agent根据用户偏好，可以：
    76|   - 用 `--cuisine`、`--max-price`、`--min-rating` 参数重新搜索
    77|   - 或从已有JSON结果中筛选排序
    78|   - 给出 Top 3-5 推荐，附上推荐理由
    79|
    80|5. **扩展搜索**：如果结果不够，Agent可以：
    81|   - 增大 `--radius`（如 3000、5000）
    82|   - 更换 `--types` 搜索其他类型
    83|   - 去掉过滤条件重新搜索
    84|
    85|## 注意事项 / Notes
    86|
    87|- 本技能仅适用于**中国大陆**地区，高德地图不覆盖海外
    88|- 人均消费和评分数据取决于高德POI数据的丰富程度，部分小店可能缺失
    89|- 脚本仅使用Python标准库，无需安装额外依赖
    90|