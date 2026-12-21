#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1])
matches = list(root.glob("**/app/src/main/java/com/azktek/browser/MainActivity.kt"))
if not matches:
    raise SystemExit("MainActivity.kt not found in extracted Android project")
p = matches[0]
s = p.read_text(encoding="utf-8")

old_new_tab = """    private fun newTab() {
        captureTabScreenshot()
        tabs.add(""); tabPreviews.add(null); currentTab = tabs.lastIndex
        web.animate().alpha(0.35f).setDuration(90).withEndAction {
            web.alpha = 1f; showHome()
        }.start()
        Toast.makeText(this, "New tab", Toast.LENGTH_SHORT).show()
    }"""
new_new_tab = """    private fun newTab() {
        captureTabScreenshot()
        tabs.add("")
        tabPreviews.add(null)
        currentTab = tabs.lastIndex
        // Open the AZTEK home screen immediately when the plus button is tapped.
        web.animate().cancel()
        web.alpha = 1f
        showHome()
        Toast.makeText(this, "New tab", Toast.LENGTH_SHORT).show()
    }"""
if old_new_tab in s:
    s = s.replace(old_new_tab, new_new_tab, 1)
elif new_new_tab not in s:
    raise SystemExit("Could not locate the expected newTab() implementation; refusing an unsafe patch")

old_colors = """                    intArrayOf(
                        blend(accent, cardBackground, 0.24f),
                        blend(accent, cardBackground, 0.43f)
                    )"""
new_colors = """                    intArrayOf(
                        blend(accent, Color.BLACK, 0.10f),
                        blend(accent, Color.WHITE, 0.06f)
                    )"""
if old_colors in s:
    s = s.replace(old_colors, new_colors, 1)
elif new_colors not in s:
    raise SystemExit("Could not locate the expected recent-tab header gradient; refusing an unsafe patch")


# Convert the legacy List mode in the actual build source to a horizontal Carousel.
mp = next(iter(root.glob("**/app/src/main/java/com/azktek/browser/MainActivity.kt")), None)
sp = next(iter(root.glob("**/app/src/main/java/com/azktek/browser/SettingsActivity.kt")), None)
if mp is None or sp is None:
    raise SystemExit("Android MainActivity.kt or SettingsActivity.kt missing")
m = mp.read_text(encoding="utf-8")
t = sp.read_text(encoding="utf-8")

pairs = [
('val listMode = recentTabsStyle == "list"',
 'val carouselMode = recentTabsStyle == "carousel" || recentTabsStyle == "list"'),
('orientation = if (listMode) LinearLayout.HORIZONTAL else LinearLayout.VERTICAL',
 'orientation = LinearLayout.VERTICAL'),
('setStroke(dp(if (listMode) 2 else 3), accent)', 'setStroke(dp(3), accent)'),
('listMode -> dp(68)', 'carouselMode -> dp(210)'),
('textSize = if (listMode) 18f else 14f', 'textSize = 14f'),
('setTextColor(if (listMode) accent else Color.rgb(137, 139, 151))',
 'setTextColor(Color.rgb(137, 139, 151))'),
('val previewWidth = if (listMode) dp(88) else -1\n            card.addView(preview, LinearLayout.LayoutParams(previewWidth, previewHeight))',
 'card.addView(preview, LinearLayout.LayoutParams(-1, previewHeight))'),
('if (listMode) blend(accent, cardBackground, 0.72f)\n                    else Color.rgb(250, 250, 252)',
 'Color.rgb(250, 250, 252)'),
('if (listMode) host.firstOrNull()?.uppercaseChar()?.toString() ?: "A"\n                    else if (url.isBlank()) "AZKTEK Start Page" else host',
 'if (url.isBlank()) "AZKTEK Start Page" else host'),
]
for before, after in pairs:
    if before in m:
        m=m.replace(before,after,1)
    elif after not in m:
        raise SystemExit("Missing expected MainActivity fragment: "+before[:70])

header='''            if (listMode) {
                card.addView(titleBar, LinearLayout.LayoutParams(0, -1, 1f))
            } else {
                card.addView(titleBar)
            }'''
if header in m:
    m=m.replace(header,'            card.addView(titleBar)',1)
elif 'card.addView(titleBar)' not in m:
    raise SystemExit("Missing recent-tab title header")

oldparams='''            } else if (listMode) {
                val params = LinearLayout.LayoutParams(-1, dp(86))
                params.bottomMargin = dp(8)
                list.addView(card, params)
            } else {
                val params = LinearLayout.LayoutParams(-1, dp(262))
                params.bottomMargin = if (visibleIndex == visibleTabs.lastIndex) dp(12) else -dp(34)
                list.addView(card, params)
            }'''
newparams='''            } else if (carouselMode) {
                val params = LinearLayout.LayoutParams(dp(286), dp(278))
                params.marginEnd = dp(14)
                list.addView(card, params)
            } else {
                val params = LinearLayout.LayoutParams(-1, dp(262))
                params.bottomMargin = if (visibleIndex == visibleTabs.lastIndex) dp(12) else -dp(34)
                list.addView(card, params)
            }'''
if oldparams in m:
    m=m.replace(oldparams,newparams,1)
elif 'LinearLayout.LayoutParams(dp(286), dp(278))' not in m:
    raise SystemExit("Missing List card layout block")

# Turn the existing vertical list container into a horizontal carousel row.
container_anchor = "        val visibleTabs = tabs.mapIndexed"
if container_anchor not in m:
    raise SystemExit("Missing visible-tabs container anchor")
m = m.replace(container_anchor,
    "        if (carouselMode) (list as? LinearLayout)?.orientation = LinearLayout.HORIZONTAL\n" + container_anchor, 1)
oldscroll = "        scroll.addView(list)"
newscroll = """        if (carouselMode) {
            val horizontalCarousel = HorizontalScrollView(this).apply {
                isHorizontalScrollBarEnabled = false
                overScrollMode = View.OVER_SCROLL_NEVER
                clipToPadding = false
                setFillViewport(false)
            }
            horizontalCarousel.addView(list, ViewGroup.LayoutParams(-2, -2))
            scroll.addView(horizontalCarousel, ViewGroup.LayoutParams(-1, -2))
        } else {
            scroll.addView(list)
        }"""
if oldscroll not in m:
    raise SystemExit("Missing scroll.addView(list) anchor")
m = m.replace(oldscroll, newscroll, 1)
mp.write_text(m,encoding="utf-8")

t=t.replace('"list" -> "List view"','"carousel", "list" -> "Carousel view"')
t=t.replace('val values = arrayOf("grid", "list", "stack")','val values = arrayOf("grid", "carousel", "stack")')
t=t.replace('val labels = arrayOf("Grid", "List", "Stack")','val labels = arrayOf("Grid", "Carousel", "Stack")')
t=t.replace('var selected = values.indexOf(prefs.getString("recent_tabs_style", "stack")).coerceAtLeast(0)',
'''val savedStyle = prefs.getString("recent_tabs_style", "stack") ?: "stack"
        var selected = values.indexOf(if (savedStyle == "list") "carousel" else savedStyle).coerceAtLeast(0)''')
oldpreview='''                "list" -> {
                    val rows = LinearLayout(this).apply {
                        orientation = LinearLayout.VERTICAL
                        setPadding(dp(7), dp(9), dp(7), dp(9))
                    }
                    repeat(4) {
                        val row = LinearLayout(this).apply {
                            orientation = LinearLayout.HORIZONTAL
                            gravity = Gravity.CENTER_VERTICAL
                        }
                        row.addView(
                            View(this).apply { background = rounded(Color.rgb(159, 168, 173), 4) },
                            LinearLayout.LayoutParams(dp(13), dp(13))
                        )
                        val line = View(this).apply {
                            background = rounded(Color.WHITE, 6)
                        }
                        val lineParams = LinearLayout.LayoutParams(0, dp(22), 1f).apply {
                            marginStart = dp(5)
                        }
                        row.addView(line, lineParams)
                        val rowParams = LinearLayout.LayoutParams(-1, dp(25))
                        rows.addView(row, rowParams)
                    }
                    tile.addView(rows, FrameLayout.LayoutParams(-1, -1))
                }'''
newpreview='''                "carousel" -> {
                    val cards = LinearLayout(this).apply {
                        orientation = LinearLayout.HORIZONTAL
                        gravity = Gravity.CENTER_VERTICAL
                        setPadding(dp(8), dp(10), dp(8), dp(10))
                    }
                    val colors = intArrayOf(Color.WHITE, Color.rgb(220, 232, 248), Color.rgb(111, 169, 240))
                    colors.forEachIndexed { index, color ->
                        val card = View(this).apply {
                            background = rounded(color, 7)
                            elevation = dp(index + 2).toFloat()
                        }
                        val params = LinearLayout.LayoutParams(dp(48), dp(88)).apply {
                            marginEnd = dp(5)
                            topMargin = dp(if (index == 1) 5 else if (index == 2) 10 else 0)
                        }
                        cards.addView(card, params)
                    }
                    tile.addView(cards, FrameLayout.LayoutParams(-1, -1))
                }'''
if oldpreview in t:
    t=t.replace(oldpreview,newpreview,1)
elif '"carousel" -> {' not in t:
    raise SystemExit("Missing List preview block in SettingsActivity")
sp.write_text(t,encoding="utf-8")
print("Converted legacy List recent tabs to horizontal Carousel")

p.write_text(s, encoding="utf-8")
print(f"Patched recent-tabs behavior and matte header colors: {p}")
