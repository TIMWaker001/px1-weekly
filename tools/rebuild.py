#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在 gh-pages 工作目录里清理超过 KEEP 天的周报目录，并重建 index.html。

有效期从目录里的 .published 标记（发布日）算起；没有标记时退回目录名日期。
"""
import datetime
import os
import shutil

KEEP = 3
ROOT = "r"


def published_date(path, name, today):
    marker = os.path.join(path, ".published")
    if os.path.exists(marker):
        try:
            with open(marker, encoding="utf-8") as f:
                return datetime.datetime.strptime(f.read().strip(), "%Y-%m-%d").date()
        except Exception:
            return today
    try:
        return datetime.datetime.strptime(name, "%Y%m%d").date()
    except ValueError:
        return None


def main():
    today = datetime.date.today()
    removed = []
    if os.path.isdir(ROOT):
        for name in sorted(os.listdir(ROOT)):
            p = os.path.join(ROOT, name)
            if not os.path.isdir(p):
                continue
            d = published_date(p, name, today)
            if d and (today - d).days >= KEEP:
                shutil.rmtree(p)
                removed.append(name)

    items = []
    if os.path.isdir(ROOT):
        items = sorted([n for n in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, n))], reverse=True)

    rows = []
    for n in items:
        label = "%s-%s-%s 周报" % (n[:4], n[4:6], n[6:])
        rows.append('<li><a href="r/%s/">%s</a> · <a href="r/%s/report.pdf">PDF</a></li>' % (n, label, n))
    body = "\n".join(rows) if rows else '<li class="empty">当前没有未过期的周报（链接有效期 3 天）。</li>'

    stamp = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    html = (
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<title>PX1 周报</title><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<style>body{font-family:system-ui,-apple-system,"Microsoft YaHei",sans-serif;max-width:720px;'
        'margin:56px auto;padding:0 20px;color:#111}h1{font-size:21px;margin:0 0 6px}'
        '.sub{color:#777;font-size:13px;margin-bottom:26px}ul{list-style:none;padding:0}'
        'li{margin:12px 0;line-height:1.7}a{color:#1a5fd0;text-decoration:none}'
        'a:hover{text-decoration:underline}.empty{color:#888}</style></head><body>'
        '<h1>PX1 周报</h1><div class="sub">链接有效期 3 天，过期自动清空 · 更新于 ' + stamp + '</div>'
        '<ul>' + body + '</ul></body></html>'
    )
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("removed:", removed)
    print("remaining:", items)


if __name__ == "__main__":
    main()
