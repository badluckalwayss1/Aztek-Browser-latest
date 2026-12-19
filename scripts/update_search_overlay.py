#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1]); p=root/'app/src/main/java/com/azktek/browser/MainActivity.kt'
s=p.read_text()
# White sheet, dark heading, history rows, icons and input controls.
if 'AZTEK_WHITE_SEARCH_POPUP' not in s:
    old='''        val sheet = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(16), dp(12), dp(16), dp(8))
            background = GradientDrawable().apply {
                setColor(Color.rgb(38, 38, 40))
'''
    new='''        // AZTEK_WHITE_SEARCH_POPUP
        val sheet = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(16), dp(12), dp(16), dp(8))
            background = GradientDrawable().apply {
                setColor(Color.WHITE)
'''
    if old not in s: raise SystemExit('popup sheet background anchor missing')
    s=s.replace(old,new,1)
    s=s.replace('setTextColor(Color.LTGRAY)','setTextColor(Color.BLACK)',2)
    s=s.replace('setTextColor(Color.rgb(205, 205, 210))','setTextColor(Color.BLACK)',1)
    s=s.replace('setTextColor(Color.GRAY)','setTextColor(Color.DKGRAY)',2)
    s=s.replace('text = query; textSize = 16f; setTextColor(Color.WHITE)','text = query; textSize = 16f; setTextColor(Color.BLACK)',1)
    s=s.replace('setColor(Color.rgb(48, 48, 50))','setColor(Color.WHITE)',1)
    s=s.replace('setStroke(dp(1), Color.rgb(78, 78, 82))','setStroke(dp(1), Color.LTGRAY)',1)
    s=s.replace('setTextColor(Color.WHITE)\n            setOnClickListener { dialog.dismiss(); newTab() }','setTextColor(Color.BLACK)\n            setOnClickListener { dialog.dismiss(); newTab() }',1)
    s=s.replace('setHintTextColor(Color.rgb(155, 155, 160))','setHintTextColor(Color.DKGRAY)',1)
    s=s.replace('setTextColor(Color.WHITE); textSize = 16f','setTextColor(Color.BLACK); textSize = 16f',1)
    s=s.replace('setTextColor(Color.WHITE); setOnClickListener { voiceSearch() }','setTextColor(Color.BLACK); setOnClickListener { voiceSearch() }',1)
    anchor='        sheet.addView(inputRow)'
    if anchor not in s: raise SystemExit('popup search input row anchor missing')
    # Reuse the existing home rainbow border class; frame overlay preserves touch handling.
    s=s.replace(anchor,'''        // AZTEK_POPUP_RAINBOW_BORDER
        val inputFrame = FrameLayout(this)
        inputFrame.addView(inputRow, FrameLayout.LayoutParams(-1, -1))
        inputFrame.addView(AztekRainbowSearchBorderView(this), FrameLayout.LayoutParams(-1, -1))
        sheet.addView(inputFrame, LinearLayout.LayoutParams(-1, dp(62)))''',1)
    p.write_text(s)
    print('Applied white popup and animated rainbow border to popup search field.')
else:
    print('White search popup already applied.')
