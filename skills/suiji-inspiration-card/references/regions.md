# 地区与随机抽签

国内从匹配范围的区划中等概率抽一次。不给范围时从全国抽，包含港澳台。

```sh
python scripts/draw_destination.py --scope 东北
python scripts/draw_destination.py --scope 湖南
python scripts/draw_destination.py --scope 杭州市
```

[区划缓存](china-counties.json)有 3,243 项，沿用国内七大区。香港和澳门归华南，台湾归华东。数据口径与来源见[致谢与素材许可](../NOTICE.md)。

- 返回 `city` 时按上级城市写，交代原结果，例如「抽中拱墅区，这张卡按杭州市写」。
- 返回 `keep` 时写抽中的县区，例如富阳区。
- 返回 `verify` 时查官方区情。能确定为核心城区时按上级城市写，否则保留原区。

抽到多个城区可能都写成同一座城市，所以成卡城市的概率会不同。

国外按指定范围核对候选，写成 `["洛桑，瑞士","根特，比利时"]` 这样的 JSON，再运行 `python scripts/draw_destination.py --candidates candidates.json`。交付时写清从本次核对的多少个候选中抽出。
