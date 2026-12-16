from pathlib import Path
import sys

root = Path(sys.argv[1])

def replace_once(text, old, new, label):
    if old not in text:
        raise SystemExit(f"Could not find expected source block: {label}")
    return text.replace(old, new, 1)

main_path = root / "app/src/main/java/com/azktek/browser/MainActivity.kt"
settings_path = root / "app/src/main/java/com/azktek/browser/SettingsActivity.kt"

main = main_path.read_text(encoding="utf-8")
main = replace_once(
    main,
    """    private fun rounded(color: Int, radius: Int): GradientDrawable =
        GradientDrawable().apply { setColor(color); cornerRadius = dp(radius).toFloat() }

    private fun animateTap(view: View) {""",
    """    private fun rounded(color: Int, radius: Int): GradientDrawable =
        GradientDrawable().apply { setColor(color); cornerRadius = dp(radius).toFloat() }

    // Rounded, subtle gold ripple; avoids the theme's rectangular yellow selector.
    private fun roundedPressRipple(radius: Int): android.graphics.drawable.Drawable {
        val mask = GradientDrawable().apply {
            setColor(Color.WHITE)
            cornerRadius = dp(radius).toFloat()
        }
        return android.graphics.drawable.RippleDrawable(
            android.content.res.ColorStateList.valueOf(Color.argb(58, 218, 166, 42)),
            GradientDrawable().apply {
                setColor(Color.TRANSPARENT)
                cornerRadius = dp(radius).toFloat()
            },
            mask
        )
    }

    private fun animateTap(view: View) {""",
    "MainActivity rounded ripple helper"
)
main = replace_once(
    main,
    """            setBackgroundResource(android.R.drawable.list_selector_background)
            setOnClickListener { action() }""",
    """            background = roundedPressRipple(18)
            setOnClickListener {
                animateTap(this)
                action()
            }""",
    "MainActivity menuEntryTile selector"
)

# Explicitly target the browser's bottom-sheet menu tile function.
tile_start = main.find("private fun menuEntryTile(")
if tile_start < 0:
    raise SystemExit("Could not find menuEntryTile()")
tile_brace = main.find("{", tile_start)
depth = 0
tile_end = None
for pos in range(tile_brace, len(main)):
    if main[pos] == "{":
        depth += 1
    elif main[pos] == "}":
        depth -= 1
        if depth == 0:
            tile_end = pos + 1
            break
if tile_end is None:
    raise SystemExit("Could not parse menuEntryTile()")
tile_fn = main[tile_start:tile_end]
if "background = roundedPressRipple(18)" not in tile_fn:
    if "setBackgroundResource(android.R.drawable.list_selector_background)" in tile_fn:
        tile_fn = tile_fn.replace(
            "setBackgroundResource(android.R.drawable.list_selector_background)",
            "background = roundedPressRipple(18)", 1
        )
    elif "isFocusable = true" in tile_fn:
        tile_fn = tile_fn.replace(
            "isFocusable = true",
            "isFocusable = true\n            background = roundedPressRipple(18)", 1
        )
    else:
        raise SystemExit("Could not find safe insertion point in menuEntryTile()")
main = main[:tile_start] + tile_fn + main[tile_end:]

main_path.write_text(main, encoding="utf-8")

settings = settings_path.read_text(encoding="utf-8")
settings = replace_once(
    settings,
    """    private fun rounded(color: Int, radius: Int) = GradientDrawable().apply {
        setColor(color)
        cornerRadius = dp(radius).toFloat()
    }

    override fun onCreate""",
    """    private fun rounded(color: Int, radius: Int) = GradientDrawable().apply {
        setColor(color)
        cornerRadius = dp(radius).toFloat()
    }

    // Rounded gold touch feedback for settings rows and category tabs.
    private fun roundedPressRipple(radius: Int): android.graphics.drawable.Drawable {
        val mask = GradientDrawable().apply {
            setColor(Color.WHITE)
            cornerRadius = dp(radius).toFloat()
        }
        return android.graphics.drawable.RippleDrawable(
            ColorStateList.valueOf(Color.argb(58, 218, 166, 42)),
            GradientDrawable().apply {
                setColor(Color.TRANSPARENT)
                cornerRadius = dp(radius).toFloat()
            },
            mask
        )
    }

    private fun animatePress(view: View) {
        view.animate().cancel()
        view.scaleX = 1f
        view.scaleY = 1f
        view.animate().scaleX(0.975f).scaleY(0.975f).setDuration(90)
            .withEndAction {
                view.animate().scaleX(1f).scaleY(1f).setDuration(180)
                    .setInterpolator(android.view.animation.OvershootInterpolator(1.1f))
                    .start()
            }.start()
    }

    override fun onCreate""",
    "SettingsActivity rounded ripple helper"
)
settings = replace_once(
    settings,
    """                isClickable = true
                isFocusable = true
                setOnClickListener {
                    if (selectedCategory != index) {""",
    """                isClickable = true
                isFocusable = true
                background = roundedPressRipple(14)
                setOnClickListener {
                    animatePress(this)
                    if (selectedCategory != index) {""",
    "SettingsActivity category tab selector"
)
settings = replace_once(
    settings,
    """            setBackgroundResource(android.R.drawable.list_selector_background)
            setOnClickListener { action() }""",
    """            background = roundedPressRipple(16)
            setOnClickListener {
                animatePress(this)
                action()
            }""",
    "SettingsActivity addRow selector"
)
main_path.write_text(main, encoding="utf-8")
settings_path.write_text(settings, encoding="utf-8")
print("Applied rounded gold ripple feedback to menu tiles, settings rows, and settings tabs.")
