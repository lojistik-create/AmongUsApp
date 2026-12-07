import os

os.makedirs("app/src/main/java/com/example/amongusdemo", exist_ok=True)

open("gradle.properties", "w").write("android.useAndroidX=true\norg.gradle.jvmargs=-Xmx2048m\n")

open("settings.gradle", "w").write("""pluginManagement {
    repositories { google(); mavenCentral(); gradlePluginPortal() }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories { google(); mavenCentral() }
}
rootProject.name = "AmongUsApp"
include ':app'
""")

open("build.gradle", "w").write("""plugins {
    id 'com.android.application' version '8.2.2' apply false
    id 'org.jetbrains.kotlin.android' version '1.9.22' apply false
}
""")

open("app/build.gradle", "w").write("""plugins {
    id 'com.android.application'
    id 'org.jetbrains.kotlin.android'
}
android {
    namespace 'com.example.amongusdemo'
    compileSdk 34
    defaultConfig {
        applicationId "com.example.amongusdemo"
        minSdk 24
        targetSdk 34
        versionCode 1
        versionName "1.0"
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_17
        targetCompatibility JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = '17' }
}
dependencies {
    implementation platform('org.jetbrains.kotlin:kotlin-bom:1.9.22')
    implementation 'androidx.appcompat:appcompat:1.6.1'
}
""")

ns = "http://" + "schemas." + "https://android.com"
open("app/src/main/AndroidManifest.xml", "w").write(f"""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="{ns}">
    <application android:allowBackup="true" android:label="Among Us Sim" android:theme="@style/Theme.AppCompat.NoActionBar">
        <activity android:name=".MainActivity" android:exported="true" android:screenOrientation="portrait">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
""")

open("app/src/main/java/com/example/amongusdemo/MainActivity.kt", "w").write("""package com.example.amongusdemo
import android.os.Bundle
import android.view.WindowManager
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        supportActionBar?.hide()
        setContentView(AmongUsGameView(this))
    }
}
""")

open("app/src/main/java/com/example/amongusdemo/AmongUsGameView.kt", "w").write("""package com.example.amongusdemo
import android.content.Context
import android.graphics.*
import android.util.AttributeSet
import android.view.MotionEvent
import android.view.View
import kotlin.math.*
import kotlin.random.Random

class AmongUsGameView @JvmOverloads constructor(
    context: Context, attrs: AttributeSet? = null, defStyleAttr: Int = 0
) : View(context, attrs, defStyleAttr) {

    data class Crewmate(
        val id: Int, val color: Int, var x: Float, var y: Float, var vx: Float, var vy: Float,
        val isImpostor: Boolean, var isAlive: Boolean = true, var facingRight: Boolean = true,
        var walkCycle: Float = 0f, var ventCooldown: Int = 0, var killCooldown: Int = 180, var inVentTimer: Int = 0
    )
    data class Vent(val id: Int, var x: Float, var y: Float, var openTimer: Int = 0)

    private val players = mutableListOf<Crewmate>()
    private val vents = mutableListOf<Vent>()
    private var isInitialized = false

    private val bodyPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val outlinePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.BLACK; style = Paint.Style.STROKE; strokeWidth = 7f; strokeJoin = Paint.Join.ROUND
    }
    private val visorPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.parseColor("#8CE2FF"); style = Paint.Style.FILL }
    private val visorHighlightPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.WHITE; style = Paint.Style.FILL }
    private val shadowPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.argb(70, 0, 0, 0); style = Paint.Style.FILL }
    private val ventBasePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.parseColor("#4A5568"); style = Paint.Style.FILL }
    private val ventHolePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.parseColor("#1A202C"); style = Paint.Style.FILL }
    private val bonePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.parseColor("#F7FAFC"); style = Paint.Style.FILL }
    private val textPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.WHITE; textSize = 42f; typeface = Typeface.DEFAULT_BOLD; textAlign = Paint.Align.CENTER
    }

    private val playerColors = listOf(
        Color.parseColor("#C51111"), Color.parseColor("#132ED1"), Color.parseColor("#117F2D"),
        Color.parseColor("#ED54BA"), Color.parseColor("#EF7D0D"), Color.parseColor("#F5F557"), Color.parseColor("#38FEDC")
    )

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
        super.onSizeChanged(w, h, oldw, oldh)
        if (!isInitialized && w > 0 && h > 0) { setupGame(w.toFloat(), h.toFloat()); isInitialized = true }
    }

    private fun setupGame(width: Float, height: Float) {
        players.clear(); vents.clear()
        val margin = 160f
        vents.add(Vent(0, margin, margin + 80f))
        vents.add(Vent(1, width - margin, margin + 80f))
        vents.add(Vent(2, margin, height - margin))
        vents.add(Vent(3, width - margin, height - margin))

        for (i in playerColors.indices) {
            val angle = Random.nextFloat() * 2 * Math.PI
            val speed = 6f + Random.nextFloat() * 3f
            players.add(Crewmate(
                i, playerColors[i],
                Random.nextFloat() * (width - 200f) + 100f,
                Random.nextFloat() * (height - 300f) + 150f,
                (cos(angle) * speed).toFloat(), (sin(angle) * speed).toFloat(), (i == 0)
            ))
        }
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        canvas.drawColor(Color.parseColor("#23272A"))
        drawFloorGrid(canvas)
        for (vent in vents) drawVent(canvas, vent)
        for (player in players.sortedBy { it.y }) {
            if (!player.isAlive) drawDeadBody(canvas, player)
            else if (player.inVentTimer <= 0) drawCrewmate(canvas, player)
        }
        val aliveCrew = players.count { it.isAlive && !it.isImpostor }
        canvas.drawText("Kalan Mürettebat: $aliveCrew  |  Sıfırlamak için dokun", width / 2f, 85f, textPaint)
        updatePhysics()
        postInvalidateOnAnimation()
    }

    private fun updatePhysics() {
        val padding = 70f
        for (vent in vents) if (vent.openTimer > 0) vent.openTimer--
        for (p in players) {
            if (!p.isAlive) continue
            if (p.ventCooldown > 0) p.ventCooldown--
            if (p.killCooldown > 0) p.killCooldown--
            if (p.inVentTimer > 0) {
                p.inVentTimer--
                if (p.inVentTimer == 0) {
                    val targetVent = vents.random()
                    p.x = targetVent.x; p.y = targetVent.y
                    targetVent.openTimer = 30; p.ventCooldown = 250
                }
                continue
            }
            if (Random.nextInt(100) < 2) {
                val angle = Random.nextFloat() * 2 * Math.PI
                val speed = hypot(p.vx.toDouble(), p.vy.toDouble())
                p.vx = (cos(angle) * speed).toFloat(); p.vy = (sin(angle) * speed).toFloat()
            }
            p.x += p.vx; p.y += p.vy; p.walkCycle += 0.25f
            if (p.x < padding) { p.x = padding; p.vx = -p.vx }
            else if (p.x > width - padding) { p.x = width - padding; p.vx = -p.vx }
            if (p.y < padding + 100f) { p.y = padding + 100f; p.vy = -p.vy }
            else if (p.y > height - padding) { p.y = height - padding; p.vy = -p.vy }
            if (p.vx > 0.2f) p.facingRight = true else if (p.vx < -0.2f) p.facingRight = false

            if (p.ventCooldown == 0) {
                for (vent in vents) {
                    if (hypot((p.x - vent.x).toDouble(), (p.y - vent.y).toDouble()) < 45.0 && Random.nextInt(100) < 15) {
                        p.inVentTimer = 45; vent.openTimer = 30; break
                    }
                }
            }
            if (p.isImpostor && p.killCooldown == 0) {
                for (target in players) {
                    if (target.id != p.id && target.isAlive && target.inVentTimer <= 0) {
                        if (hypot((p.x - target.x).toDouble(), (p.y - target.y).toDouble()) < 85.0) {
                            p.x = target.x; p.y = target.y; target.isAlive = false; p.killCooldown = 240; break
                        }
                    }
                }
            }
        }
    }

    private fun drawFloorGrid(canvas: Canvas) {
        val gridPaint = Paint().apply { color = Color.parseColor("#2C2F33"); strokeWidth = 4f }
        var x = 0f; while (x < width) { canvas.drawLine(x, 0f, x, height.toFloat(), gridPaint); x += 120f }
        var y = 0f; while (y < height) { canvas.drawLine(0f, y, width.toFloat(), y, gridPaint); y += 120f }
    }

    private fun drawVent(canvas: Canvas, vent: Vent) {
        val rect = RectF(vent.x - 55f, vent.y - 35f, vent.x + 55f, vent.y + 35f)
        canvas.drawRoundRect(rect, 12f, 12f, ventBasePaint)
        canvas.drawRoundRect(rect, 12f, 12f, outlinePaint)
        if (vent.openTimer > 0) {
            val holeRect = RectF(vent.x - 42f, vent.y - 22f, vent.x + 42f, vent.y + 22f)
            canvas.drawRoundRect(holeRect, 8f, 8f, ventHolePaint)
        } else {
            for (i in -25..25 step 25) canvas.drawLine(vent.x - 35f, vent.y + i * 0.7f, vent.x + 35f, vent.y + i * 0.7f, outlinePaint)
        }
    }
