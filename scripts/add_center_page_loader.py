#!/usr/bin/env python3
"""Show a Chrome-style centered circular indicator while WebView pages load."""
from pathlib import Path
import re, sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
source = root / "app/src/main/java/com/aztek/browser/MainActivity.kt"
code = source.read_text(encoding="utf-8")

if "AZTEK_CENTER_PAGE_LOADER" not in code:
    # Replace the direct WebView attachment with a FrameLayout that hosts the page
    # and a centered indeterminate circular progress indicator above it.
    attach = "        root.addView(web, LinearLayout.LayoutParams(-1, 0, 1f))"
    if attach not in code:
        raise SystemExit("Could not find WebView root attachment for page loader")
    wrapper = """        // AZTEK_CENTER_PAGE_LOADER: Chrome-like loading spinner over the webpage.
        val pageFrame = FrameLayout(this)
        pageFrame.addView(web, FrameLayout.LayoutParams(-1, -1))
        val pageLoadingIndicator = android.widget.ProgressBar(
            this, null, android.R.attr.progressBarStyleLarge
        ).apply {
            isIndeterminate = true
            indeterminateTintList = android.content.res.ColorStateList.valueOf(Color.rgb(245, 160, 175))
            visibility = View.GONE
            contentDescription = "Page loading"
        }
        pageFrame.addView(
            pageLoadingIndicator,
            FrameLayout.LayoutParams(dp(42), dp(42), Gravity.CENTER)
        )
        """
    code = code.replace(attach, wrapper + "        root.addView(pageFrame, LinearLayout.LayoutParams(-1, 0, 1f))", 1)

    # Add callbacks to the existing WebViewClient rather than replacing it,
    # preserving its existing navigation, download and error handling.
    match = re.search(r"(web\\.webViewClient\\s*=\\s*object\\s*:\\s*WebViewClient\\(\\)\\s*\\{)", code)
    if not match:
        raise SystemExit("Could not locate existing WebViewClient to attach page-loading callbacks")
    start = """            override fun onPageStarted(view: WebView?, url: String?, favicon: android.graphics.Bitmap?) {
                super.onPageStarted(view, url, favicon)
                pageLoadingIndicator.visibility = View.VISIBLE
            }
            override fun onPageFinished(view: WebView?, url: String?) {
                super.onPageFinished(view, url)
                pageLoadingIndicator.visibility = View.GONE
            }
"""
    # Avoid duplicate overrides if the project already has these callbacks.
    body_start = match.end()
    body_end = code.find("\n        }", body_start)
    body = code[body_start:body_end if body_end >= 0 else len(code)]
    if "override fun onPageStarted" not in body:
        code = code[:body_start] + "\n" + start + code[body_start:]

    # Keep the spinner visible for explicit reload gestures/buttons even if the
    # WebView callback is delivered a moment later.
    code = code.replace('status.text = "Refreshing…"\\n                        web.reload()', 'status.text = "Refreshing…"; pageLoadingIndicator.visibility = View.VISIBLE\\n                        web.reload()')
    code = code.replace('status.text = "Refreshing…"\\n                    web.reload()', 'status.text = "Refreshing…"; pageLoadingIndicator.visibility = View.VISIBLE\\n                    web.reload()')

    source.write_text(code, encoding="utf-8")
    print("Added centered animated page-loading indicator.")
else:
    print("Centered page-loading indicator already present; no changes needed.")
