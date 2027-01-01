
[app]
title = Download Video
package.name = downloadvideo
package.domain = com.megakyle
source.dir = .
source.include_exts = py,kv,png,jpg,atlas
version = 1.0.0
requirements = python3,kivy,yt-dlp,ffmpeg
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 36
android.minapi = 24
android.ndk = 29
android.ndk_api = 24
android.archs = arm64-v8a
android.accept_sdk_license = True
android.sdk_path = /usr/local/lib/android/sdk
android.skip_update = True
p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 1
