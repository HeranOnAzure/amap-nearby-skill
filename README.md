# amap-nearby-skill

基于高德地图API的中国附近餐厅搜索与智能推荐工具。

## 功能

- 支持中文地址或经纬度坐标输入
- 搜索附近餐饮POI（含评分、人均消费、菜系、距离）
- 按距离/评分/价格排序
- 菜系、价格、评分过滤
- JSON和文本两种输出格式
- 仅使用Python标准库，无额外依赖

## 使用前准备

1. 注册[高德开放平台](https://console.amap.com/)开发者账号（免费）
2. 创建应用，获取 **Web服务** 类型的 API Key
3. 设置环境变量：
   ```bash
   export AMAP_API_KEY="your_api_key_here"
   ```

## 快速开始

```bash
# 按地址搜索
python3 amap_nearby.py --address "上海市浦东新区陆家嘴"

# 按坐标搜索，筛选日料，人均150以内
python3 amap_nearby.py --lat 31.2397 --lon 121.4998 --cuisine 日料 --max-price 150

# JSON输出
python3 amap_nearby.py --address "北京望京SOHO" --json --limit 10

# 按评分排序，最低4分
python3 amap_nearby.py --address "深圳南山科技园" --sort rating --min-rating 4
```

## 参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--address` | 中文地址，自动地理编码 | — |
| `--lat` / `--lon` | 纬度/经度坐标 | — |
| `--city` | 城市名称（辅助地理编码） | — |
| `--types` | POI类型代码 | `050000`（餐饮服务） |
| `--radius` | 搜索半径（米） | `1500` |
| `--limit` | 最大返回数量 | `20` |
| `--sort` | 排序：distance, rating, cost | `distance` |
| `--cuisine` | 菜系关键词过滤 | — |
| `--max-price` | 人均消费上限（元） | — |
| `--min-rating` | 最低评分 | — |
| `--json` | JSON格式输出 | false |

## 适用范围

仅适用于 **中国大陆** 地区（高德地图覆盖范围）。

## License

MIT
