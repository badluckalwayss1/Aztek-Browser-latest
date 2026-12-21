#!/usr/bin/env python3
"""Install AZTEK Recent Tabs with switchable Grid, Card and Stack layouts."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
main = root / 'app/src/main/java/com/azktek/browser/MainActivity.kt'
if not main.exists():
    raise SystemExit(f'MainActivity not found: {main}')
s = main.read_text(encoding='utf-8')
start = s.find('    private fun showTabs() {')
end = s.find('    private fun showWorkspacePicker() {', start)
if start < 0 or end < 0:
    raise SystemExit('Could not locate showTabs() boundaries')

method = r'''    // AZKTEK_RECENT_TABS_LAYOUTS
    private fun showTabs() {
        captureTabScreenshot()
        val savedLayout = prefs.getString("recent_tabs_style", "stack") ?: "stack"
        var selectedLayout = when (savedLayout.lowercase()) {
            "grid" -> "Grid"
            "carousel", "card", "list" -> "Carousel"
            else -> "Stack"
        }
        val screen = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = GradientDrawable(
                GradientDrawable.Orientation.TL_BR,
                intArrayOf(Color.rgb(18, 19, 20), Color.rgb(27, 27, 29), Color.rgb(12, 13, 14))
            )
        }
        val header = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(18), dp(14), dp(18), dp(8))
        }
        header.addView(TextView(this).apply {
            text = "Recent Tabs"
            textSize = 23f
            setTypeface(typeface, android.graphics.Typeface.BOLD)
            setTextColor(Color.WHITE)
        })
        header.addView(TextView(this).apply {
            text = "Choose how your tabs are displayed"
            textSize = 12f
            setTextColor(Color.rgb(160, 160, 166))
            setPadding(0, dp(3), 0, dp(10))
        })
        val selector = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
            background = rounded(Color.rgb(35, 35, 38), 14)
            setPadding(dp(4), dp(4), dp(4), dp(4))
        }
        val content = FrameLayout(this)
        val buttons = mutableMapOf<String, TextView>()
        fun makeTabCard(index: Int, width: Int, height: Int): View {
            val url = tabs.getOrNull(index).orEmpty()
            val host = if (url.isBlank()) "AZTEK Start Page" else
                url.removePrefix("https://").removePrefix("http://").substringBefore("/").ifBlank { url }.take(42)
            val card = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                background = rounded(Color.rgb(25, 25, 27), 17).apply {
                    if (index == currentTab) setStroke(dp(2), Color.rgb(218, 183, 94))
                }
                clipToOutline = true
                elevation = dp(if (index == currentTab) 12 else 5).toFloat()
                setOnClickListener { selectTab(index) }
            }
            val titleBar = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(11), 0, dp(6), 0)
                setBackground(
                    rounded(
                        when (index % 5) {
                            0 -> Color.rgb(255, 166, 158) // #FFA69E coral
                            1 -> Color.rgb(250, 243, 221) // #FAF3DD cream
                            2 -> Color.rgb(184, 242, 230) // #B8F2E6 mint
                            3 -> Color.rgb(174, 217, 224) // #AED9E0 pale blue
                            else -> Color.rgb(94, 100, 114) // #5E6472 slate
                        },
                        14
                    )
                )
            }
            titleBar.addView(TextView(this).apply {
                text = host
                textSize = 13f
                maxLines = 1
                ellipsize = android.text.TextUtils.TruncateAt.END
                setTextColor(Color.rgb(230, 230, 234))
                gravity = Gravity.CENTER_VERTICAL
            }, LinearLayout.LayoutParams(0, dp(46), 1f))
            titleBar.addView(TextView(this).apply {
                text = "×"
                textSize = 24f
                gravity = Gravity.CENTER
                setTextColor(Color.rgb(195, 195, 200))
                contentDescription = "Close $host tab"
                setOnClickListener {
                    closeTab(index)
                    showTabs()
                }
            }, LinearLayout.LayoutParams(dp(38), dp(44)))
            card.addView(titleBar)
            val preview = FrameLayout(this).apply { setBackgroundColor(Color.rgb(17, 17, 18)) }
            val bitmap = tabPreviews.getOrNull(index)
            if (bitmap != null) {
                preview.addView(ImageView(this).apply {
                    scaleType = ImageView.ScaleType.CENTER_CROP
                    setImageBitmap(bitmap)
                    contentDescription = "Preview of $host"
                }, FrameLayout.LayoutParams(-1, -1))
            } else {
                preview.addView(TextView(this).apply {
                    text = if (url.isBlank()) "AZTEK Browser" else host
                    textSize = 15f
                    gravity = Gravity.CENTER
                    setTextColor(Color.rgb(160, 160, 166))
                    setPadding(dp(12), dp(8), dp(12), dp(8))
                }, FrameLayout.LayoutParams(-1, -1))
            }
            card.addView(preview, LinearLayout.LayoutParams(-1, 0, 1f))
            card.layoutParams = LinearLayout.LayoutParams(width, height)
            return card
        }
        fun renderTabs(layout: String) {
            selectedLayout = layout
            prefs.edit().putString("recent_tabs_style", layout.lowercase()).apply()
            buttons.forEach { (name, button) ->
                button.background = rounded(
                    if (name == layout) Color.rgb(126, 83, 29) else Color.TRANSPARENT, 10
                )
                button.setTextColor(if (name == layout) Color.WHITE else Color.rgb(180, 180, 186))
            }
            content.removeAllViews()
            val screenWidth = resources.displayMetrics.widthPixels
            when (layout) {
                "Grid" -> {
                    val scroll = ScrollView(this).apply { isFillViewport = true }
                    val column = LinearLayout(this).apply {
                        orientation = LinearLayout.VERTICAL
                        setPadding(dp(8), dp(10), dp(8), dp(18))
                    }
                    var i = 0
                    while (i < tabs.size) {
                        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
                        for (j in 0..1) {
                            val index = i + j
                            if (index < tabs.size) {
                                val cell = LinearLayout(this).apply { setPadding(dp(5), dp(5), dp(5), dp(5)) }
                                cell.addView(makeTabCard(index, -1, dp(235)), LinearLayout.LayoutParams(-1, dp(235)))
                                row.addView(cell, LinearLayout.LayoutParams(0, dp(245), 1f))
                            } else {
                                row.addView(View(this), LinearLayout.LayoutParams(0, dp(245), 1f))
                            }
                        }
                        column.addView(row)
                        i += 2
                    }
                    scroll.addView(column)
                    content.addView(scroll, FrameLayout.LayoutParams(-1, -1))
                }
                "Stack" -> {
                    val scroll = ScrollView(this).apply { isFillViewport = true }
                    val pile = LinearLayout(this).apply {
                        orientation = LinearLayout.VERTICAL
                        setPadding(dp(20), dp(18), dp(20), dp(28))
                    }
                    tabs.indices.forEach { index ->
                        val holder = LinearLayout(this).apply {
                            orientation = LinearLayout.VERTICAL
                            setPadding(dp(2), if (index == 0) 0 else dp(8), dp(2), dp(8))
                        }
                        holder.addView(makeTabCard(index, -1, dp(210)), LinearLayout.LayoutParams(-1, dp(210)))
                        pile.addView(holder)
                    }
                    scroll.addView(pile)
                    content.addView(scroll, FrameLayout.LayoutParams(-1, -1))
                }
                "Carousel" -> {
                    val scroll = HorizontalScrollView(this).apply {
                        isHorizontalScrollBarEnabled = false
                        overScrollMode = View.OVER_SCROLL_NEVER
                        isFillViewport = false
                        setPadding(0, dp(12), 0, dp(12))
                    }
                    val row = LinearLayout(this).apply {
                        orientation = LinearLayout.HORIZONTAL
                        gravity = Gravity.CENTER_VERTICAL
                        setPadding(dp(14), 0, dp(14), 0)
                    }
                    val width = (screenWidth * 0.84f).toInt()
                    val height = (resources.displayMetrics.heightPixels * 0.59f).toInt()
                    tabs.indices.forEach { index ->
                        val card = makeTabCard(index, width, height)
                        val lp = card.layoutParams as LinearLayout.LayoutParams
                        lp.marginStart = dp(9)
                        lp.marginEnd = dp(9)
                        card.layoutParams = lp
                        row.addView(card)
                    }
                    scroll.addView(row)
                    content.addView(scroll, FrameLayout.LayoutParams(-1, -1))
                    scroll.post {
                        val target = (currentTab * (width + dp(18)) -
                            (screenWidth - width) / 2).coerceAtLeast(0)
                        scroll.smoothScrollTo(target, 0)
                    }
                }
            }
        }
        listOf("Grid", "Carousel", "Stack").forEach { name ->
            val button = TextView(this).apply {
                text = name
                textSize = 13f
                gravity = Gravity.CENTER
                setPadding(dp(12), dp(9), dp(12), dp(9))
                isClickable = true
                isFocusable = true
                setOnClickListener { renderTabs(name) }
            }
            buttons[name] = button
            selector.addView(button, LinearLayout.LayoutParams(0, dp(40), 1f))
        }
        header.addView(selector)
        screen.addView(header)
        screen.addView(content, LinearLayout.LayoutParams(-1, 0, 1f))
        val bottom = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
            setPadding(dp(12), dp(8), dp(12), dp(12))
            setBackgroundColor(Color.rgb(20, 20, 21))
        }
        fun bottomAction(symbol: String, description: String, action: () -> Unit, primary: Boolean = false) {
            val item = TextView(this).apply {
                text = symbol
                textSize = if (primary) 36f else 29f
                gravity = Gravity.CENTER
                setTextColor(if (primary) Color.rgb(244, 220, 160) else Color.rgb(175, 175, 181))
                contentDescription = description
                isClickable = true
                isFocusable = true
                setOnClickListener { action() }
                if (primary) background = rounded(Color.rgb(126, 83, 29), 50)
            }
            bottom.addView(item, LinearLayout.LayoutParams(if (primary) dp(68) else dp(76), dp(62)))
        }
        bottomAction("◉", "Private tabs", {
            incognitoMode = !incognitoMode
            Toast.makeText(this, if (incognitoMode) "Private mode on" else "Private mode off", Toast.LENGTH_SHORT).show()
        })
        bottomAction("＋", "New tab", { newTab() }, true)
        bottomAction("↶", "Return to browser", { selectTab(currentTab) })
        screen.addView(bottom)
        renderTabs(selectedLayout)
        setContentView(screen)
        applySystemBarInsets(screen)
    }

'''
s = s[:start] + method + s[end:]
main.write_text(s, encoding='utf-8')
print('Installed switchable Grid, Card and Stack Recent Tabs layouts.')
