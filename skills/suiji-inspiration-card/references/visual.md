# 图文卡

1. 按[示例 JSON](../assets/example-anshan.json)填文案。每条体验的 `sources` 从 1 起编号。可用的实景照写明地点、作者、来源和许可，参见[致谢与素材许可](../NOTICE.md)。取不到照片时省略 `photo`。
2. 用 Python 3.9 或更新版本渲染[模板](../assets/card.html)。照片路径相对于输入 JSON，图片会内嵌在 HTML 中。

   ```sh
   python "<Skill 目录>/scripts/render_card.py" "<输入 JSON>" "<输出目录>/card.html"
   ```

3. 在浏览器打开 HTML，检查照片和链接，再截整张卡输出 PNG。宿主只能生成 HTML 时交付 HTML。
