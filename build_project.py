import os, subprocess

os.makedirs("app/src/main/java/com/example/slimepets", exist_ok=True)
os.makedirs("app/src/main/res/drawable", exist_ok=True)
os.makedirs("app/src/main/res/xml", exist_ok=True)
open("gradle.properties", "w").write("android.useAndroidX=true\norg.gradle.jvmargs=-Xmx2048m\n")

if not os.path.exists("app/release.keystore"):
    subprocess.run([
        "keytool", "-genkeypair", "-v", "-keystore", "app/release.keystore",
        "-alias", "slimekey", "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
        "-storepass", "slime1234", "-keypass", "slime1234",
        "-dname", "CN=SlimePets, OU=Game, O=Studio, L=Istanbul, S=TR, C=TR"
    ], check=False)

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
    defaultConfig { applicationId "com.example.slimepets"; minSdk 26; targetSdk 34; versionCode 5; versionName "1.4" }
    signingConfigs {
        release {
            storeFile file("release.keystore"); storePassword "slime1234"; keyAlias "slimekey"; keyPassword "slime1234"
        }
    }
    buildTypes {
        release { signingConfig signingConfigs.release; minifyEnabled false }
    }
    compileOptions { sourceCompatibility JavaVersion.VERSION_17; targetCompatibility JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = '17' }
}
dependencies { implementation platform('org.jetbrains.kotlin:kotlin-bom:1.9.22'); implementation 'androidx.appcompat:appcompat:1.6.1' }""")

ns = "http://" + "schemas." + "android.com" + "/apk/res/android"
open("app/src/main/res/drawable/ic_slime_launcher.xml", "w").write(f"""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="{ns}" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#0F172A" android:pathData="M0,0h108v108h-108z"/>
    <path android:fillColor="#38BDF8" android:pathData="M24,68 C24,40 40,28 54,28 C68,28 84,40 84,68 C84,78 72,82 54,82 C36,82 24,78 24,68 Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M54,54 m-11,0 a11,11 0 1,0 22,0 a11,11 0 1,0 -22,0"/>
    <path android:fillColor="#0F172A" android:pathData="M54,54 m-5,0 a5,5 0 1,0 10,0 a5,5 0 1,0 -10,0"/>
    <path android:fillColor="#F472B6" android:pathData="M36,34 L42,20 L48,32 Z"/>
    <path android:fillColor="#F472B6" android:pathData="M72,34 L66,20 L60,32 Z"/>
</vector>""")

open("app/src/main/res/xml/slime_dream.xml", "w").write(f"""<?xml version="1.0" encoding="utf-8"?>
<dream xmlns:android="{ns}" />""")

open("app/src/main/AndroidManifest.xml", "w").write(f"""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="{ns}">
    <uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_SPECIAL_USE" />
    <application android:allowBackup="true" android:icon="@drawable/ic_slime_launcher" android:label="Slime Pets" android:theme="@style/Theme.AppCompat.NoActionBar">
        <activity android:name=".MainActivity" android:exported="true" android:screenOrientation="portrait">
            <intent-filter><action android:name="android.intent.action.MAIN" /><category android:name="android.intent.category.LAUNCHER" /></intent-filter>
        </activity>
        <service android:name=".OverlayService" android:exported="false" android:foregroundServiceType="specialUse" />
        <service android:name=".SlimeDreamService" android:exported="true" android:label="Slime Pets" android:permission="android.permission.BIND_DREAM_SERVICE">
            <intent-filter>
                <action android:name="android.service.dreams.DreamService" />
                <category android:name="android.intent.category.DEFAULT" />
            </intent-filter>
            <meta-data android:name="android.service.dream" android:resource="@xml/slime_dream" />
        </service>
    </application>
</manifest>""")

with open("main_code.txt") as f:
    open("app/src/main/java/com/example/slimepets/MainActivity.kt", "w").write(f.read())

with open("game_code.txt") as f:
    open("app/src/main/java/com/example/slimepets/OverlayService.kt", "w").write(f.read())
