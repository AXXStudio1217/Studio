# pngcanvas

零依賴的 PNG 畫布：純 Python（zlib + struct）直接寫 PNG，內建 5×7 點陣字型（ASCII）。
這台 Android 機上 Pillow 是 shim、沒有 matplotlib／cairosvg，所以自畫。

## 怎麼跑

    cd tools/pngcanvas
    python3 example.py        # → example.png

## 它證明什麼

- 不需要任何影像套件就能產生真彩 PNG（8-bit RGB、filter 0、zlib 壓縮）。
- 本工作室的 asmcfg `--png` 就是用它畫的（tools/asmcfg/out/*.png）。
- 限制：點陣字只有 ASCII；小寫會被轉大寫；沒有抗鋸齒。

## API 摘要

    c = Canvas(w, h)            # 預設深色底
    c.px(x, y, (r,g,b))
    c.rect(x, y, w, h, fill=..., outline=..., t=2)
    c.hline / c.vline / c.line / c.arrow(x0,y0,x1,y1,c,t=2)
    c.text(x, y, s, color, scale=2)   # 回傳下一段 x
    c.save(path)

## 檔案

    pngcanvas.py   本體（6,208 B）
    example.py     畫一張示範圖 → example.png
