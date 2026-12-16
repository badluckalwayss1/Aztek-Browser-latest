#!/usr/bin/env python3
"""Add first-install animated welcome + scrollable terms acceptance flow."""
from pathlib import Path
import re, sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
src = root / "app/src/main/java/com/azktek/browser"
main = src / "MainActivity.kt"
if not main.exists():
    raise SystemExit(f"MainActivity not found: {main}")
s = main.read_text(encoding="utf-8")
if "AZTEK_FIRST_INSTALL_GATE" not in s:
    pattern = re.compile(r"(override fun onCreate\(savedInstanceState: Bundle\?\)\s*\{\s*super\.onCreate\(savedInstanceState\)\s*)")
    m = pattern.search(s)
    if not m:
        raise SystemExit("Could not safely find MainActivity.onCreate entry point")
    gate = """// AZTEK_FIRST_INSTALL_GATE: show onboarding once, before browser UI.
        if (!getSharedPreferences("aztek_first_run", MODE_PRIVATE).getBoolean("accepted_terms", false)) {
            startActivity(Intent(this, WelcomeActivity::class.java))
            finish()
            return
        }
        """
    s = s[:m.end()] + gate + s[m.end():]
    if "import android.content.Intent" not in s:
        s = s.replace("package com.azktek.browser", "package com.azktek.browser\n\nimport android.content.Intent", 1)
    main.write_text(s, encoding="utf-8")

welcome = src / "WelcomeActivity.kt"
welcome.write_text("""package com.azktek.browser

import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.view.animation.DecelerateInterpolator
import android.widget.Button
import android.widget.CheckBox
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.core.view.WindowCompat

class WelcomeActivity : Activity() {
    private val bg = Color.rgb(13, 15, 25)
    private val gold = Color.rgb(244, 194, 100)
    private val pink = Color.rgb(255, 76, 139)
    private lateinit var page: LinearLayout

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        WindowCompat.setDecorFitsSystemWindows(window, true)
        window.statusBarColor = bg
        window.navigationBarColor = bg
        window.navigationBarDividerColor = bg
        showWelcome()
    }

    private fun rounded(color: Int, stroke: Int = Color.TRANSPARENT): GradientDrawable =
        GradientDrawable().apply {
            cornerRadius = 24f
            setColor(color)
            if (stroke != Color.TRANSPARENT) setStroke(2, stroke)
        }

    private fun text(value: String, size: Float, color: Int, bold: Boolean = false): TextView =
        TextView(this).apply {
            text = value
            textSize = size
            setTextColor(color)
            if (bold) setTypeface(typeface, Typeface.BOLD)
            gravity = Gravity.CENTER
        }

    private fun base(title: String, subtitle: String): LinearLayout {
        page = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(22, 10, 22, 16)
            background = GradientDrawable(
                GradientDrawable.Orientation.TL_BR,
                intArrayOf(Color.rgb(12, 14, 24), Color.rgb(40, 20, 42), Color.rgb(12, 24, 39))
            )
        }
        page.addView(text("AZKTEK", 15f, gold, true), LinearLayout.LayoutParams(-1, 32))
        page.addView(text(title, 30f, Color.WHITE, true), LinearLayout.LayoutParams(-1, 58))
        page.addView(text(subtitle, 15f, Color.rgb(210, 210, 222)), LinearLayout.LayoutParams(-1, 56))
        setContentView(page)
        return page
    }

    private fun showWelcome() {
        base("Browse beyond.", "A smoother way to explore the web.")
        val content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
        }
        val emblem = TextView(this).apply {
            text = "✦"
            textSize = 64f
            setTextColor(gold)
            gravity = Gravity.CENTER
            background = rounded(Color.argb(45, 255, 255, 255), pink)
            elevation = 12f
        }
        content.addView(emblem, LinearLayout.LayoutParams(112, 112).apply {
            topMargin = 18; bottomMargin = 18
        })
        emblem.alpha = 0f
        emblem.scaleX = 0.7f
        emblem.scaleY = 0.7f
        emblem.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(650)
            .setInterpolator(DecelerateInterpolator()).start()
        content.addView(text("Your web. Your way.", 20f, Color.WHITE, true),
            LinearLayout.LayoutParams(-1, 48))
        content.addView(text("Fast access, thoughtful tools and a browser experience made for you.",
            14f, Color.rgb(205, 205, 218)), LinearLayout.LayoutParams(-1, 64))
        val scroll = ScrollView(this).apply {
            isFillViewport = true
            addView(content)
            overScrollMode = View.OVER_SCROLL_IF_CONTENT_SCROLLS
        }
        page.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        val next = Button(this).apply {
            text = "GET STARTED"
            isAllCaps = false
            textSize = 16f
            setTextColor(Color.rgb(24, 20, 30))
            background = rounded(gold)
            setOnClickListener { showTerms() }
        }
        page.addView(next, LinearLayout.LayoutParams(-1, 52).apply {
            topMargin = 10; bottomMargin = 4
        })
        page.addView(text("Welcome to AZKTEK Browser", 12f, Color.GRAY),
            LinearLayout.LayoutParams(-1, 22))
    }

    private fun showTerms() {
        base("Terms & Agreement", "Please read these basic terms before using AZKTEK Browser.")
        val terms = TextView(this).apply {
            textSize = 14f
            setTextColor(Color.rgb(232, 232, 240))
            setLineSpacing(5f, 1f)
            text = listOf(
                "1. ACCEPTANCE",
                "By selecting I Agree, you confirm that you have read and agree to these terms.",
                "2. RESPONSIBLE USE",
                "Use the browser lawfully. You are responsible for the websites you visit, content you access, and information you submit online.",
                "3. THIRD-PARTY WEBSITES",
                "AZKTEK Browser can open websites and services operated by others. Those services have their own terms, content and privacy practices. Use them at your discretion.",
                "4. CONTENT AND AVAILABILITY",
                "Websites may change, become unavailable, or display content that AZKTEK Browser does not control. Browser features may be updated or changed.",
                "5. SECURITY",
                "Keep your device and browser updated. Do not submit sensitive information to websites unless you trust the website and connection.",
                "6. ACCEPTANCE",
                "If you do not agree to these terms, do not continue using AZKTEK Browser. You can close this screen without accepting."
            ).joinToString("\\n\\n")
        }
        val scroll = ScrollView(this).apply {
            isFillViewport = false
            background = rounded(Color.argb(55, 255, 255, 255))
            addView(terms)
        }
        page.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f).apply {
            topMargin = 14; bottomMargin = 12
        })
        val agree = CheckBox(this).apply {
            text = "I have read and agree to the Terms & Agreement"
            textSize = 13f
            setTextColor(Color.WHITE)
            buttonTintList = android.content.res.ColorStateList.valueOf(gold)
        }
        page.addView(agree, LinearLayout.LayoutParams(-1, 54))
        val accept = Button(this).apply {
            text = "AGREE & CONTINUE"
            isAllCaps = false
            isEnabled = false
            textSize = 15f
            setTextColor(Color.rgb(24, 20, 30))
            background = rounded(gold)
            agree.setOnCheckedChangeListener { _, checked -> isEnabled = checked }
            setOnClickListener {
                getSharedPreferences("aztek_first_run", MODE_PRIVATE)
                    .edit().putBoolean("accepted_terms", true).apply()
                startActivity(Intent(this@WelcomeActivity, MainActivity::class.java))
                finish()
            }
        }
        page.addView(accept, LinearLayout.LayoutParams(-1, 54).apply { topMargin = 8 })
    }

    override fun onBackPressed() {
        if (page.childCount > 0) showWelcome() else super.onBackPressed()
    }
}
""", encoding="utf-8")

manifest = root / "app/src/main/AndroidManifest.xml"
if not manifest.exists():
    raise SystemExit("AndroidManifest.xml not found")
m = manifest.read_text(encoding="utf-8")
if "WelcomeActivity" not in m:
    decl = '        <activity android:name=".WelcomeActivity" android:exported="false" />\n'
    pos = m.find("<application")
    close = m.find(">", pos)
    if pos < 0 or close < 0:
        raise SystemExit("Could not locate application tag in manifest")
    m = m[:close+1] + "\n" + decl + m[close+1:]
    manifest.write_text(m, encoding="utf-8")
print("Added animated first-run welcome and terms acceptance screen.")
