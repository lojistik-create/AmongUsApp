import os

os.makedirs("app/src/main/java/com/example/amongusoverlay", exist_ok=True)
open("gradle.properties", "w").write("android.useAndroidX=true\norg.gradle.jvmargs=-Xmx2048m\n")

open("settings.gradle", "w").write("""pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement { repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS); repositories { google(); mavenCentral() } }
rootProject.name = "AmongUsOverlay"
include ':app'""")

open("build.gradle", "w").write("""plugins {
    id 'com.android.application' version '8.2.2' apply false
    id 'org.jetbrains.kotlin.android' version '1.9.22' apply false
}""")

open("app/build.gradle", "w").write("""plugins { id 'com.android.application'; id 'org.jetbrains.kotlin.android' }
android {
    namespace 'com.example.amongusoverlay'; compileSdk 34
    defaultConfig { applicationId "com.example.amongusoverlay"; minSdk 26; targetSdk 34; versionCode 1; versionName "1.0" }
    compileOptions { sourceCompatibility JavaVersion.VERSION_17; targetCompatibility JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = '17' }
}
dependencies { implementation platform('org.jetbrains.kotlin:kotlin-bom:1.9.22'); implementation 'androidx.appcompat:appcompat:1.6.1' }""")

ns = "http://" + "schemas." + "android.com" + "/apk/res/android"
open("app/src/main/AndroidManifest.xml", "w").write(f"""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="{ns}">
    <uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_SPECIAL_USE" />
    <application android:allowBackup="true" android:label="Among Us Overlay" android:theme="@style/Theme.AppCompat.Light.DarkActionBar">
        <activity android:name=".MainActivity" android:exported="true">
            <intent-filter><action android:name="android.intent.action.MAIN" /><category android:name="android.intent.category.LAUNCHER" /></intent-filter>
        </activity>
        <service android:name=".OverlayService" android:exported="false" android:foregroundServiceType="specialUse" />
    </application>
</manifest>""")

open("app/src/main/java/com/example/amongusoverlay/MainActivity.kt", "w").write("""package com.example.amongusoverlay
import android.content.Intent; import android.net.Uri; import android.os.Build; import android.os.Bundle; import android.provider.Settings
import android.widget.*; import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val layout = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(60, 100, 60, 60) }

        val txtCount = TextView(this).apply { text = "Hero Sayısı: 6"; textSize = 18f }
        val seekCount = SeekBar(this).apply { max = 14; progress = 5 }
        seekCount.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(s: SeekBar?, p: Int, f: Boolean) { txtCount.text = "Hero Sayısı: ${p + 1}" }
            override fun onStartTrackingTouch(s: SeekBar?) {}
            override fun onStopTrackingTouch(s: SeekBar?) {}
        })

        val txtAlpha = TextView(this).apply { text = "Saydamlık (Görünürlük): %100"; textSize = 18f; setPadding(0, 40, 0, 0) }
        val seekAlpha = SeekBar(this).apply { max = 80; progress = 80 }
        seekAlpha.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(s: SeekBar?, p: Int, f: Boolean) { txtAlpha.text = "Saydamlık (Görünürlük): %${p + 20}" }
            override fun onStartTrackingTouch(s: SeekBar?) {}
            override fun onStopTrackingTouch(s: SeekBar?) {}
        })

        val btnStart = Button(this).apply { text = "Karakterleri Başlat" }
        val btnStop = Button(this).apply { text = "Durdur ve Kapat" }

        layout.addView(txtCount); layout.addView(seekCount)
        layout.addView(txtAlpha); layout.addView(seekAlpha)
        layout.addView(btnStart); layout.addView(btnStop)
        setContentView(layout)

        btnStart.setOnClickListener {
            if (!Settings.canDrawOverlays(this)) {
                startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:$packageName")))
            } else {
                stopService(Intent(this, OverlayService::class.java))
                val intent = Intent(this, OverlayService::class.java).apply {
                    putExtra("HERO_COUNT", seekCount.progress + 1)
                    putExtra("ALPHA_PERCENT", seekAlpha.progress + 20)
                }
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) startForegroundService(intent) else startService(intent)
                finish()
            }
        }
        btnStop.setOnClickListener { stopService(Intent(this, OverlayService::class.java)) }
    }
}""")

with open("game_code.txt") as f:
    open("app/src/main/java/com/example/amongusoverlay/OverlayService.kt", "w").write(f.read())
