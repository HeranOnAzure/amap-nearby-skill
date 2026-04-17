     1|#!/usr/bin/env python3
     2|"""
     3|amap_nearby.py — 基于高德地图API搜索附近餐厅
     4|Standalone script using only Python stdlib.
     5|"""
     6|
     7|import argparse
     8|import json
     9|import os
    10|import sys
    11|import urllib.request
    12|import urllib.parse
    13|import urllib.error
    14|
    15|DEFAULT_API_KEY="61026b...140f"
    16|GEOCODE_URL = "https://restapi.amap.com/v3/geocode/geo"
    17|POI_AROUND_URL = "https://restapi.amap.com/v5/place/around"
    18|
    19|
    20|def get_api_key():
    21|    return os.environ.get("AMAP_API_KEY", DEFAULT_API_KEY)
    22|
    23|
    24|def api_get(url, params):
    25|    qs = urllib.parse.urlencode(params)
    26|    full_url = f"{url}?{qs}"
    27|    try:
    28|        req = urllib.request.Request(full_url, headers={"User-Agent": "amap-nearby/1.0"})
    29|        with urllib.request.urlopen(req, timeout=10) as resp:
    30|            return json.loads(resp.read().decode("utf-8"))
    31|    except urllib.error.HTTPError as e:
    32|        print(f"错误: HTTP {e.code} — {e.reason}", file=sys.stderr)
    33|        sys.exit(1)
    34|    except urllib.error.URLError as e:
    35|        print(f"错误: 网络请求失败 — {e.reason}", file=sys.stderr)
    36|        sys.exit(1)
    37|
    38|
    39|def geocode(address, city=""):
    40|    key = get_api_key()
    41|    params = {"address": address, "key": key}
    42|    if city:
    43|        params["city"] = city
    44|    data = api_get(GEOCODE_URL, params)
    45|    if data.get("status") != "1" or not data.get("geocodes"):
    46|        print(f"错误: 无法解析地址 '{address}'", file=sys.stderr)
    47|        if data.get("info"):
    48|            print(f"  API信息: {data['info']}", file=sys.stderr)
    49|        sys.exit(1)
    50|    location = data["geocodes"][0]["location"]  # "lon,lat"
    51|    lon, lat = location.split(",")
    52|    return float(lat), float(lon)
    53|
    54|
    55|def search_nearby(lat, lon, types="050000", radius=1500, limit=20, sort="distance"):
    56|    key = get_api_key()
    57|    sortrule = "distance" if sort == "distance" else "weight"
    58|    params = {
    59|        "key": key,
    60|        "location": f"{lon},{lat}",
    61|        "types": types,
    62|        "radius": str(radius),
    63|        "sortrule": sortrule,
    64|        "page_size": str(min(limit, 25)),
    65|        "show_fields": "business,navi",
    66|    }
    67|    data = api_get(POI_AROUND_URL, params)
    68|    if data.get("status") != "1":
    69|        print(f"错误: POI搜索失败 — {data.get('info', '未知错误')}", file=sys.stderr)
    70|        sys.exit(1)
    71|    return data.get("pois", [])
    72|
    73|
    74|def parse_poi(poi):
    75|    """Extract useful fields from a POI result."""
    76|    biz = poi.get("business", {}) or {}
    77|    navi = poi.get("navi", {}) or {}
    78|    cost = biz.get("cost", "") or ""
    79|    rating = biz.get("rating", "") or biz.get("score", "") or ""
    80|    tel = biz.get("tel", "") or poi.get("tel", "") or ""
    81|    # Parse cost — could be like "35" or ""
    82|    cost_val = None
    83|    if cost:
    84|        try:
    85|            cost_val = float(cost)
    86|        except (ValueError, TypeError):
    87|            pass
    88|    rating_val = None
    89|    if rating:
    90|        try:
    91|            rating_val = float(rating)
    92|        except (ValueError, TypeError):
    93|            pass
    94|
    95|    loc = poi.get("location", "")
    96|    lon_s, lat_s = "", ""
    97|    if "," in loc:
    98|        lon_s, lat_s = loc.split(",", 1)
    99|
   100|    return {
   101|        "name": poi.get("name", ""),
   102|        "type": poi.get("type", ""),
   103|        "typecode": poi.get("typecode", ""),
   104|        "distance": int(poi.get("distance", 0) or 0),
   105|        "cost": cost_val,
   106|        "rating": rating_val,
   107|        "address": poi.get("address", ""),
   108|        "tel": tel,
   109|        "lat": lat_s,
   110|        "lon": lon_s,
   111|        "cityname": poi.get("cityname", ""),
   112|        "adname": poi.get("adname", ""),
   113|    }
   114|
   115|
   116|def filter_results(results, cuisine=None, max_price=None, min_rating=None):
   117|    filtered = []
   118|    for r in results:
   119|        if cuisine and cuisine not in r["type"] and cuisine not in r["name"]:
   120|            continue
   121|        if max_price is not None and r["cost"] is not None and r["cost"] > max_price:
   122|            continue
   123|        if min_rating is not None and r["rating"] is not None and r["rating"] < min_rating:
   124|            continue
   125|        filtered.append(r)
   126|    return filtered
   127|
   128|
   129|def sort_results(results, sort="distance"):
   130|    if sort == "rating":
   131|        return sorted(results, key=lambda r: -(r["rating"] or 0))
   132|    elif sort == "cost":
   133|        return sorted(results, key=lambda r: r["cost"] if r["cost"] is not None else 9999)
   134|    else:
   135|        return sorted(results, key=lambda r: r["distance"])
   136|
   137|
   138|def format_text(results):
   139|    if not results:
   140|        print("未找到符合条件的餐厅。")
   141|        return
   142|    print(f"找到 {len(results)} 家餐厅：\n")
   143|    for i, r in enumerate(results, 1):
   144|        print(f"{'='*50}")
   145|        print(f"  {i}. {r['name']}")
   146|        print(f"  菜系/类型: {r['type']}")
   147|        print(f"  距离: {r['distance']}米")
   148|        cost_str = f"¥{r['cost']:.0f}" if r['cost'] else "未知"
   149|        print(f"  人均消费: {cost_str}")
   150|        rating_str = f"{r['rating']}" if r['rating'] else "未知"
   151|        print(f"  评分: {rating_str}")
   152|        print(f"  地址: {r['address']}")
   153|        if r['tel']:
   154|            print(f"  电话: {r['tel']}")
   155|        if r['lat'] and r['lon']:
   156|            print(f"  地图: https://www.google.com/maps?q={r['lat']},{r['lon']}")
   157|        print()
   158|
   159|
   160|def main():
   161|    parser = argparse.ArgumentParser(description="高德地图附近餐厅搜索")
   162|    parser.add_argument("--address", help="中文地址（自动地理编码）")
   163|    parser.add_argument("--lat", type=float, help="纬度")
   164|    parser.add_argument("--lon", type=float, help="经度")
   165|    parser.add_argument("--city", default="", help="城市提示（辅助地理编码）")
   166|    parser.add_argument("--types", default="050000", help="POI类型代码 (default: 050000 餐饮)")
   167|    parser.add_argument("--radius", type=int, default=1500, help="搜索半径/米 (default: 1500)")
   168|    parser.add_argument("--limit", type=int, default=20, help="最大结果数 (default: 20)")
   169|    parser.add_argument("--sort", choices=["distance", "rating", "cost"], default="distance", help="排序方式")
   170|    parser.add_argument("--cuisine", help="菜系关键词过滤 (如 火锅, 日料, 川菜)")
   171|    parser.add_argument("--max-price", type=float, help="人均消费上限")
   172|    parser.add_argument("--min-rating", type=float, help="最低评分")
   173|    parser.add_argument("--json", action="store_true", dest="json_output", help="JSON格式输出")
   174|    args = parser.parse_args()
   175|
   176|    # Resolve location
   177|    if args.address:
   178|        lat, lon = geocode(args.address, args.city)
   179|    elif args.lat is not None and args.lon is not None:
   180|        lat, lon = args.lat, args.lon
   181|    else:
   182|        print("错误: 请提供 --address 或 --lat/--lon", file=sys.stderr)
   183|        sys.exit(1)
   184|
   185|    # Search
   186|    pois = search_nearby(lat, lon, args.types, args.radius, args.limit, args.sort)
   187|    results = [parse_poi(p) for p in pois]
   188|
   189|    # Filter
   190|    results = filter_results(results, args.cuisine, args.max_price, args.min_rating)
   191|
   192|    # Sort
   193|    results = sort_results(results, args.sort)
   194|
   195|    # Trim to limit
   196|    results = results[:args.limit]
   197|
   198|    # Output
   199|    if args.json_output:
   200|        print(json.dumps(results, ensure_ascii=False, indent=2))
   201|    else:
   202|        format_text(results)
   203|
   204|
   205|if __name__ == "__main__":
   206|    main()
   207|