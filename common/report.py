"""Build self-contained browser reports for an individual fit or a comparison."""

from html import escape
import json
from math import hypot
from pathlib import Path

from common.runtime import run_id


REFERENCE = "#24628c"
FIT_COLORS = ("#a54319", "#237568", "#6847a3", "#9a2869", "#54600b", "#594e47")


def fit_chart(task, reference, fits):
    if task == "curve":
        order = lambda row: row["t"]
        series = [("参考轨迹", REFERENCE, [], [[row["x"], row["y"]] for row in sorted(reference, key=order)])]
        for index, (label, rows) in enumerate(fits):
            points = [[row["prediction_x"], row["prediction_y"]] for row in sorted(rows, key=order)]
            series.append((label, FIT_COLORS[index % len(FIT_COLORS)], [7, 5], points))
        return {"title": "拟合轨迹", "x_label": "x", "y_label": "y", "equal_scale": True, "series": series}

    series = [("参考值", REFERENCE, [], [[row["sample_id"], row["target"]] for row in reference])]
    for index, (label, rows) in enumerate(fits):
        points = [[row["sample_id"], row["prediction"]] for row in rows]
        series.append((label, FIT_COLORS[index % len(FIT_COLORS)], [7, 5], points))
    return {"title": "参考值与预测值", "x_label": "样本编号", "y_label": "数值", "integer_x": True, "series": series}


def error_chart(task, fits):
    axis = "t" if task == "curve" else "sample_id"
    series = []
    for index, (label, rows) in enumerate(fits):
        points = []
        for row in sorted(rows, key=lambda row: row[axis]):
            if task == "curve":
                error = hypot(row["prediction_x"] - row["x"], row["prediction_y"] - row["y"])
            else:
                error = abs(row["prediction"] - row["target"])
            points.append([row[axis], error])
        series.append((label, FIT_COLORS[index % len(FIT_COLORS)], [], points))
    return {"title": "逐样本误差", "x_label": "t" if task == "curve" else "样本编号",
            "y_label": "点距" if task == "curve" else "绝对误差", "integer_x": task != "curve",
            "error_axis": True, "series": series}


def write_report(path, title, description, charts, table_title, columns, rows):
    headings = "".join(f'<th scope="col">{escape(column)}</th>' for column in columns)
    body = "\n".join("<tr>" + "".join(f"<td>{escape(str(value))}</td>" for value in row) + "</tr>" for row in rows)
    panels = []
    for chart_index, chart in enumerate(charts):
        legend = []
        for series_index, (label, color, dash, _) in enumerate(chart["series"]):
            style = f"border-color:{color};border-top-style:{'dashed' if dash else 'solid'}"
            legend.append(f'<label><input type="checkbox" data-series="{series_index}" checked>'
                          f'<span class="swatch" style="{style}" aria-hidden="true"></span>{escape(label)}</label>')
        panels.append(
            f'<section aria-labelledby="chart-{chart_index}"><h2 id="chart-{chart_index}">{escape(chart["title"])}</h2>'
            f'<figure><figcaption>{"".join(legend)}</figcaption><canvas data-chart="{chart_index}" role="img" '
            f'aria-labelledby="chart-{chart_index}">曲线的汇总见下方表格。</canvas></figure></section>'
        )
    # Escape '<' in case a run label could otherwise terminate the inline data script.
    plot_data = json.dumps(charts, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c")
    script = Path(__file__).with_name("view_chart.js").read_text(encoding="utf-8")
    html = f"""<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<style>
  body {{ margin: 2rem auto; padding: 0 1.25rem; max-width: 60rem;
          background: #f8fafc; color: #192637; font: 16px/1.6 system-ui, sans-serif; }}
  h1 {{ overflow-wrap: anywhere; line-height: 1.25; }}
  h2 {{ margin-top: 1.6rem; font-size: 1.125rem; }}
  figure {{ margin: 0; padding: .75rem 1rem; background: white; border: 1px solid #d5dde7; }}
  figcaption {{ display: flex; flex-wrap: wrap; gap: .5rem 1.25rem; font-size: .875rem; }}
  figcaption label {{ display: inline-flex; align-items: center; gap: .35rem; }}
  .swatch {{ width: 1.25rem; border-top: 3px solid; }}
  canvas {{ display: block; width: 100%; height: clamp(240px, 52vw, 365px); }}
  .table {{ overflow: auto; }}
  table {{ width: 100%; border-collapse: collapse; background: white; }}
  th, td {{ text-align: left; padding: .55rem .7rem; border-bottom: 1px solid #d5dde7; }}
  thead {{ background: #22577a; color: white; }}
  td {{ font-variant-numeric: tabular-nums; }}
</style>
<main>
  <h1>{escape(title)}</h1>
  <p>{escape(description)}</p>
  {"".join(panels)}
  <h2>{escape(table_title)}</h2>
  <div class="table"><table><thead><tr>{headings}</tr></thead><tbody>{body}</tbody></table></div>
</main>
<script id="series-data" type="application/json">{plot_data}</script>
<script>{script}</script>
</html>
"""
    staged = path.with_name(f".{path.stem}-{run_id()}.html")
    try:
        staged.write_text(html, encoding="utf-8")
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)
