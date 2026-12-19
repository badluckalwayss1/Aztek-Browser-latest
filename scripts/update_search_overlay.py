#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1]); p=root/'app/src/main/java/com/azktek/browser/MainActivity.kt'
s=p.read_text()
old='''        val searchGlow = FrameLayout(this).apply {
            background = GradientDrawable(
                GradientDrawable.Orientation.LEFT_RIGHT,
                intArrayOf(Color.rgb(255, 76, 105), Color.rgb(151, 72, 255))
            ).apply { cornerRadius = dp(42).toFloat() }
            elevation = dp(12).toFloat()
            setPadding(dp(2), dp(2), dp(2), dp(2))
        }
'''
new='''        val searchGlow = FrameLayout(this).apply {
            setBackgroundColor(Color.TRANSPARENT)
            elevation = dp(4).toFloat()
            clipChildren = false
            clipToPadding = false
            setPadding(dp(2), dp(2), dp(2), dp(2))
        }
'''
if old in s: s=s.replace(old,new,1)
anchor='        searchGlow.addView(address, FrameLayout.LayoutParams(-1, -1))'
if 'AZTEK_HOME_RAINBOW_BORDER' not in s:
    if anchor not in s: raise SystemExit('home search insertion point missing')
    s=s.replace(anchor,anchor+'''
        // AZTEK_HOME_RAINBOW_BORDER
        searchGlow.addView(AztekRainbowSearchBorderView(this), FrameLayout.LayoutParams(-1, -1))
        searchGlow.post {
            val lp = searchGlow.layoutParams
            if (lp != null && searchGlow.width > dp(24)) {
                lp.width = searchGlow.width - dp(24)
                searchGlow.layoutParams = lp
                searchGlow.translationX = dp(12).toFloat()
            }
        }''',1)
# White popup sheet and dark text/icons.
s=s.replace('setColor(Color.rgb(38, 38, 40))','setColor(Color.WHITE)',1)
s=s.replace('setTextColor(Color.LTGRAY)','setTextColor(Color.BLACK)',1)
s=s.replace('setTextColor(Color.rgb(205, 205, 210))','setTextColor(Color.BLACK)',1)
s=s.replace('setTextColor(Color.GRAY)','setTextColor(Color.DKGRAY)',2)
s=s.replace('text = query; textSize = 16f; setTextColor(Color.WHITE)','text = query; textSize = 16f; setTextColor(Color.BLACK)',1)
s=s.replace('setColor(Color.rgb(48, 48, 50))','setColor(Color.WHITE)',1)
s=s.replace('setStroke(dp(1), Color.rgb(78, 78, 82))','setStroke(dp(1), Color.LTGRAY)',1)
s=s.replace('setTextColor(Color.WHITE)\n            setOnClickListener { dialog.dismiss(); newTab() }','setTextColor(Color.BLACK)\n            setOnClickListener { dialog.dismiss(); newTab() }',1)
s=s.replace('setHintTextColor(Color.rgb(155, 155, 160))','setHintTextColor(Color.DKGRAY)',1)
s=s.replace('setTextColor(Color.WHITE); textSize = 16f','setTextColor(Color.BLACK); textSize = 16f',1)
s=s.replace('setTextColor(Color.WHITE); setOnClickListener { voiceSearch() }','setTextColor(Color.BLACK); setOnClickListener { voiceSearch() }',1)
anchor2='        sheet.addView(inputRow)'
if 'AZTEK_POPUP_RAINBOW_BORDER' not in s:
    if anchor2 not in s: raise SystemExit('popup input row insertion point missing')
    s=s.replace(anchor2,'''        // AZTEK_POPUP_RAINBOW_BORDER: frame overlays border without intercepting taps.
        val inputFrame = FrameLayout(this)
        inputFrame.addView(inputRow, FrameLayout.LayoutParams(-1, -1))
        inputFrame.addView(AztekRainbowSearchBorderView(this), FrameLayout.LayoutParams(-1, -1))
        sheet.addView(inputFrame, LinearLayout.LayoutParams(-1, dp(62)))''',1)
if 'private class AztekRainbowSearchBorderView' not in s:
    s += r"""

/** Continuously rotating, thin rainbow outline with no outer glow. */
private class AztekRainbowSearchBorderView(context: android.content.Context) : View(context) {
    private val density = resources.displayMetrics.density
    private val colors = intArrayOf(
        Color.rgb(255,55,90), Color.rgb(255,165,45), Color.rgb(255,235,65),
        Color.rgb(65,225,130), Color.rgb(45,195,255), Color.rgb(95,105,255),
        Color.rgb(205,75,255), Color.rgb(255,55,90)
    )
    private var angle=0f
    private var shader: android.graphics.SweepGradient?=null
    private val matrix=android.graphics.Matrix()
    private val paint=android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
        style=android.graphics.Paint.Style.STROKE; strokeWidth=3.2f*density
    }
    init {
        isClickable=false; isFocusable=false
        setLayerType(View.LAYER_TYPE_SOFTWARE,null)
        android.animation.ValueAnimator.ofFloat(0f,360f).apply {
            duration=4200L; repeatCount=android.animation.ValueAnimator.INFINITE
            interpolator=android.view.animation.LinearInterpolator()
            addUpdateListener { angle=it.animatedValue as Float; invalidate() }; start()
        }
    }
    override fun onSizeChanged(w:Int,h:Int,oldw:Int,oldh:Int) {
        super.onSizeChanged(w,h,oldw,oldh)
        if(w>0 && h>0) { shader=android.graphics.SweepGradient(w/2f,h/2f,colors,null); paint.shader=shader }
    }
    override fun onDraw(canvas:android.graphics.Canvas) {
        super.onDraw(canvas); if(width<=0 || height<=0) return
        val inset=paint.strokeWidth/2f
        matrix.setRotate(angle,width/2f,height/2f); shader?.setLocalMatrix(matrix)
        canvas.drawRoundRect(android.graphics.RectF(inset,inset,width-inset,height-inset),
            40f*density,40f*density,paint)
    }
}
"""
p.write_text(s)
print("Applied white search popup and animated rainbow borders.")
