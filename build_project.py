import os

os.makedirs("app/src/main/java/com/example/slimepets", exist_ok=True)
os.makedirs("app/src/main/res/drawable", exist_ok=True)
open("gradle.properties", "w").write("android.useAndroidX=true\norg.gradle.jvmargs=-Xmx2048m\n")

open("settings.gradle", "w").write("""pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement { repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS); repositories { google(); mavenCentral() } }
rootProject.name = "SlimePets"
include ':app'""")

open("build.gradle", "w").write("""plugins {
    id 'com.android.application' version '8.2.2' apply false
    id 'org.jetbrains.kotlin.android' version '1.9.22' apply false
}""")

open("app/build.gradle", "w").write("""plugins { id 'com.android.application'; id 'org.jetbrains.kotlin.android' }
android {
    namespace 'com.example.slimepets'; compileSdk 34
    defaultConfig { applicationId "com.example.slimepets"; minSdk 26; targetSdk 34; versionCode 1; versionName "1.0" }
    compileOptions { sourceCompatibility JavaVersion.VERSION_17; targetCompatibility JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = '17' }
}
dependencies { implementation platform('org.jetbrains.kotlin:kotlin-bom:1.9.22'); implementation 'androidx.appcompat:appcompat:1.6.1' }""")

ns = "http://" + "schemas." + "android.com" + "/apk/res/android"

# Özel Vektörel Uygulama İkonu
open("app/src/main/res/drawable/ic_slime_launcher.xml", "w").write(f"""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="{ns}" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#1E293B" android:pathData="M0,0h108v108h-108z"/>
    <path android:fillColor="#38BDF8" android:pathData="M24,68 C24,40 40,28 54,28 C68,28 84,40 84,68 C84,78 72,82 54,82 C36,82 24,78 24,68 Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M54,54 m-11,0 a11,11 0 1,0 22,0 a11,11 0 1,0 -22,0"/>
    <path android:fillColor="#0F172A" android:pathData="M54,54 m-5,0 a5,5 0 1,0 10,0 a5,5 0 1,0 -10,0"/>
    <path android:fillColor="#F472B6" android:pathData="M36,34 L42,20 L48,32 Z"/>
    <path android:fillColor="#F472B6" android:pathData="M72,34 L66,20 L60,32 Z"/>
</vector>""")

open("app/src/main/AndroidManifest.xml", "w").write(f"""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="{ns}">
    <uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_SPECIAL_USE" />
    <application android:allowBackup="true" android:icon="@drawable/ic_slime_launcher" android:label="Slime Pets" android:theme="@style/Theme.AppCompat.Light.DarkActionBar">
        <activity android:name=".MainActivity" android:exported="true">
            <intent-filter><action android:name="android.intent.action.MAIN" /><category android:name="android.intent.category.LAUNCHER" /></intent-filter>
        </activity>
        <service android:name=".OverlayService" android:exported="false" android:foregroundServiceType="specialUse" />
    </application>
</manifest>""")

open("app/src/main/java/com/example/slimepets/MainActivity.kt", "w").write("""package com.example.slimepets
import android.content.Intent; import android.net.Uri; import android.os.Build; import android.os.Bundle; import android.provider.Settings
import android.widget.*; import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val scroll = ScrollView(this)
        val layout = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(55, 60, 55, 60) }

        val title = TextView(this).apply { text = "Slime Pets - Karakter Seçimi"; textSize = 21f; setPadding(0,0,0,25) }
        layout.addView(title)

        val heroNames = listOf(
            "1. Kiklop (Tek Gözlü - Işın Saldırısı)",
            "2. Boynuzlu (Kızıl Şeytan - Alev Atışı)",
            "3. Tavşan Kulak (Dansçı - Müzik & Dans)",
            "4. Kedi Kulak (Ressam - Kalp & Yıldız Çizer)",
            "5. Taçlı Kral (Zıplayan Altın Jel)",
            "6. Uzaylı Anten (Işınlanma Ustası)",
            "7. Ninja Bandana (Hızlı Gölge)",
            "8. Büyücü Şapka (Sihirli Baloncuk)",
            "9. Melek Kanat (Süzülen Jel)",
            "10. Robot Vizör (Lazer Tarayıcı)"
        )

        val checkBoxes = mutableListOf<CheckBox>()
        for (i in heroNames.indices) {
            val cb = CheckBox(this).apply { text = heroNames[i]; isChecked = (i < 4); textSize = 15f; setPadding(10, 14, 10, 14) }
            checkBoxes.add(cb); layout.addView(cb)
        }

        val txtAlpha = TextView(this).apply { text = "Saydamlık: %100"; textSize = 17f; setPadding(0, 35, 0, 10) }
        val seekAlpha = SeekBar(this).apply { max = 80; progress = 80 }
        seekAlpha.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(s: SeekBar?, p: Int, f: Boolean) { txtAlpha.text = "Saydamlık: %${p + 20}" }
            override fun onStartTrackingTouch(s: SeekBar?) {}
            override fun onStopTrackingTouch(s: SeekBar?) {}
        })

        val btnStart = Button(this).apply { text = "Seçilen Heroları Başlat" }
        val btnStop = Button(this).apply { text = "Durdur ve Kapat" }

        layout.addView(txtAlpha); layout.addView(seekAlpha)
        layout.addView(btnStart); layout.addView(btnStop)
        scroll.addView(layout); setContentView(scroll)

        btnStart.setOnClickListener {
            val selected = ArrayList<Int>()
            for (i in checkBoxes.indices) if (checkBoxes[i].isChecked) selected.add(i)
            if (selected.isEmpty()) { Toast.makeText(this, "En az 1 hero seçmelisin!", Toast.LENGTH_SHORT).show(); return@setOnClickListener }

            if (!Settings.canDrawOverlays(this)) {
                startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:$packageName")))
            } else {
                stopService(Intent(this, OverlayService::class.java))
                val intent = Intent(this, OverlayService::class.java).apply {
                    putIntegerArrayListExtra("SELECTED_HEROES", selected)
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
    open("app/src/main/java/com/example/slimepets/OverlayService.kt", "w").write(f.read())
