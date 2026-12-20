#!/usr/bin/env python3
"""Replace AZKTEK's recent-tabs list with a swipeable preview-card carousel."""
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
if 'AZKTEK_RECENT_TABS_CAROUSEL' in s:
    print('Recent tabs carousel already installed.')
    raise SystemExit(0)
method = r'''    // AZKTEK_RECENT_TABS_CAROUSEL
    private fun showTabs() {
        captureTabScreenshot()
        val screen = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            background = GradientDrawable(
                GradientDrawable.Orientation.TL_BR,
                intArrayOf(Color.rgb(18, 19, 20), Color.rgb(27, 27, 29), Color.rgb(12, 13, 14))
            )
        }
        val carousel = HorizontalScrollView(this).apply {
            isHorizontalScrollBarEnabled = false
            overScrollMode = View.OVER_SCROLL_NEVER
            clipToPadding = false
            isFillViewport = false
            setPadding(0, dp(12), 0, dp(12))
        }
        val cards = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(14), 0, dp(14), 0)
        }
        val cardWidth = (resources.displayMetrics.widthPixels * 0.72f).toInt()
        val cardHeight = (resources.displayMetrics.heightPixels * 0.61f).toInt()
        tabs.forEachIndexed { index, url ->
            val host = if (url.isBlank()) "AZKTEK Start Page" else
                url.removePrefix("https://").removePrefix("http://").substringBefore("/").ifBlank { url }.take(42)
            val card = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                background = rounded(Color.rgb(25, 25, 27), 17)
                clipToOutline = true
                elevation = dp(if (index == currentTab) 12 else 5).toFloat()
                if (index == currentTab) background = rounded(Color.rgb(25, 25, 27), 17).apply {
                    setStroke(dp(2), Color.rgb(218, 183, 94))
                }
                setOnClickListener { selectTab(index) }
            }
            val titleBar = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(13), 0, dp(9), 0)
                setBackgroundColor(Color.rgb(31, 31, 33))
            }
            titleBar.addView(TextView(this).apply {
                text = host
                textSize = 14f
                maxLines = 1
                ellipsize = android.text.TextUtils.TruncateAt.END
                setTextColor(Color.rgb(220, 220, 224))
                gravity = Gravity.CENTER_VERTICAL
            }, LinearLayout.LayoutParams(0, dp(52), 1f))
            titleBar.addView(TextView(this).apply {
                text = "×"
                textSize = 25f
                gravity = Gravity.CENTER
                setTextColor(Color.rgb(190, 190, 195))
                contentDescription = "Close $host tab"
                setOnClickListener { closeTab(index) }
            }, LinearLayout.LayoutParams(dp(38), dp(44)))
            card.addView(titleBar)
            val preview = FrameLayout(this).apply { setBackgroundColor(Color.rgb(17, 17, 18)) }
            val shot = ImageView(this).apply {
                scaleType = ImageView.ScaleType.FIT_CENTER
                setBackgroundColor(Color.rgb(17, 17, 18))
                setImageBitmap(tabPreviews.getOrNull(index))
                contentDescription = "Preview of $host"
            }
            preview.addView(shot, FrameLayout.LayoutParams(-1, -1))
            if (tabPreviews.getOrNull(index) == null) {
                preview.addView(TextView(this).apply {
                    text = if (url.isBlank()) "AZTEK Browser" else host
                    textSize = 16f
                    gravity = Gravity.CENTER
                    setTextColor(Color.rgb(160, 160, 166))
                    setPadding(dp(14), dp(10), dp(14), dp(10))
                }, FrameLayout.LayoutParams(-1, -1))
            }
            card.addView(preview, LinearLayout.LayoutParams(-1, 0, 1f))
            val params = LinearLayout.LayoutParams(cardWidth, cardHeight)
            params.marginStart = dp(9)
            params.marginEnd = dp(9)
            cards.addView(card, params)
            card.alpha = 0f
            card.translationY = dp(20).toFloat()
            card.animate().alpha(1f).translationY(0f).setStartDelay(index * 45L)
                .setDuration(260).start()
        }
        carousel.addView(cards)
        screen.addView(carousel, LinearLayout.LayoutParams(-1, 0, 1f))
        carousel.post {
            val target = (currentTab * (cardWidth + dp(18)) - (resources.displayMetrics.widthPixels - cardWidth) / 2)
                .coerceAtLeast(0)
            carousel.smoothScrollTo(target, 0)
        }
        val bottom = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
            setPadding(dp(12), dp(8), dp(12), dp(12))
            setBackgroundColor(Color.rgb(20, 20, 21))
        }
        fun bottomAction(symbol: String, description: String, action: () -> Unit, isPrimary: Boolean = false) {
            val item = TextView(this).apply {
                text = symbol
                textSize = if (isPrimary) 36f else 29f
                gravity = Gravity.CENTER
                setTextColor(if (isPrimary) Color.rgb(244, 220, 160) else Color.rgb(175, 175, 181))
                contentDescription = description
                isClickable = true
                isFocusable = true
                setOnClickListener { action() }
                if (isPrimary) background = rounded(Color.rgb(126, 83, 29), 50)
            }
            val width = if (isPrimary) dp(68) else dp(76)
            bottom.addView(item, LinearLayout.LayoutParams(width, dp(62)))
        }
        bottomAction("◉", "Private tabs", {
            incognitoMode = !incognitoMode
            Toast.makeText(this, if (incognitoMode) "Private mode on" else "Private mode off", Toast.LENGTH_SHORT).show()
        })
        bottomAction("＋", "New tab", { newTab() }, true)
        bottomAction("↶", "Return to browser", { selectTab(currentTab) })
        screen.addView(bottom)
        setContentView(screen)
        applySystemBarInsets(screen)
    }

'''
s = s[:start] + method + s[end:]
main.write_text(s, encoding='utf-8')
print('Installed AZKTEK swipeable recent-tabs preview carousel.')
