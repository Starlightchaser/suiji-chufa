"""Draw a travel destination uniformly from a checked list."""

import argparse
import json
import random
import sys
from pathlib import Path


INDEX = Path(__file__).resolve().parents[1] / "references" / "china-counties.json"
TERRITORIES = {"香港特别行政区", "澳门特别行政区", "台湾省"}
ALIASES = str.maketrans("臺灣區縣國東華門", "台湾区县国东华门")


def normalize(name):
    return name.strip().translate(ALIASES).removesuffix("地区")


def domestic_pool(scopes):
    provinces = json.loads(INDEX.read_text(encoding="utf-8"))["provinces"]
    pools = {}
    for province in provinces:
        name = province["name"]
        for code, unit, city, resolution in province["units"]:
            record = {
                "code": code,
                "region": province["region"],
                "province": name,
                "city": city,
                "drawn": unit,
                "destination": city if resolution == "city" else unit,
                "resolution": resolution,
            }
            labels = ["全国", "中国", province["region"], name, *province["aliases"]]
            labels.extend(["港澳台"] if name in TERRITORIES else ["中国大陆", "大陆"])
            if city and city != name:
                labels.extend([city, city.removesuffix("市")])
            for label in {normalize(label) for label in labels}:
                pools.setdefault(label, {})[code] = record

    result = {}
    for scope in scopes:
        matching = pools.get(normalize(scope))
        if not matching:
            raise ValueError(f"国内缓存没有范围「{scope}」。国外范围请传入已核对的 --candidates。")
        result.update(matching)
    return list(result.values())


def foreign_pool(path):
    candidates = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(candidates, list) or not candidates:
        raise ValueError("候选文件须为包含地名的非空 JSON 数组。")
    names = {}
    for entry in candidates:
        if not isinstance(entry, str) or not entry.strip():
            raise ValueError("候选必须写成「城市，国家」字符串。")
        names[entry.strip()] = {"destination": entry.strip()}
    return list(names.values())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--scope", nargs="+", help="全国、大区、省级或市级范围")
    modes.add_argument("--candidates", type=Path, help="已核对的国外候选 JSON")
    args = parser.parse_args()
    try:
        pool = foreign_pool(args.candidates) if args.candidates else domestic_pool(args.scope or ["全国"])
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")
    destination = random.choice(pool)
    print(json.dumps({**destination, "pool_size": len(pool)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
