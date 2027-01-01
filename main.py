
import os
import io
import threading
import traceback
from functools import partial

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import StringProperty, NumericProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.utils import get_color_from_hex
from yt_dlp import YoutubeDL

KV = r"""
#:import dp kivy.metrics.dp
<Root>:
    orientation: "vertical"
    padding: dp(18)
    spacing: dp(14)
    canvas.before:
        Color:
            rgba: app.bg
        Rectangle:
            pos: self.pos
            size: self.size
    BoxLayout:
        size_hint_y: None
        height: dp(54)
        spacing: dp(10)
        Label:
            text: "▶"
            font_size: "30sp"
            color: app.blue
            size_hint_x: None
            width: dp(42)
        BoxLayout:
            orientation: "vertical"
            Label:
                text: "Download Video"
                color: app.text
                font_size: "21sp"
                bold: True
                halign: "left"
                text_size: self.size
            Label:
                text: "Descargas de vídeo y audio"
                color: app.muted
                font_size: "12sp"
                halign: "left"
                text_size: self.size
    BoxLayout:
        orientation: "vertical"
        padding: dp(15)
        spacing: dp(12)
        size_hint_y: None
        height: dp(230)
        canvas.before:
            Color:
                rgba: app.panel
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [dp(18)]
        Label:
            text: "ENLACE DEL VÍDEO"
            color: app.muted
            font_size: "11sp"
            bold: True
            size_hint_y: None
            height: dp(20)
            halign: "left"
            text_size: self.size
        TextInput:
            id: url_input
            hint_text: "Pega aquí la URL..."
            multiline: False
            size_hint_y: None
            height: dp(48)
            padding: [dp(12), dp(13)]
            background_normal: ""
            background_active: ""
            background_color: app.input_bg
            foreground_color: app.text
            hint_text_color: app.muted
            cursor_color: app.blue
        Label:
            text: "FORMATO"
            color: app.muted
            font_size: "11sp"
            bold: True
            size_hint_y: None
            height: dp(18)
            halign: "left"
            text_size: self.size
        Spinner:
            id: mode_spinner
            text: "Vídeo (mejor calidad)"
            values: ["Vídeo (mejor calidad)", "Vídeo (hasta 720p)", "Solo audio (MP3)"]
            size_hint_y: None
            height: dp(44)
            background_normal: ""
            background_color: app.input_bg
            color: app.text
        Button:
            text: "DESCARGAR"
            size_hint_y: None
            height: dp(48)
            background_normal: ""
            background_color: app.blue
            color: app.button_text
            bold: True
            on_release: root.start_download()
    BoxLayout:
        orientation: "vertical"
        padding: dp(15)
        spacing: dp(10)
        canvas.before:
            Color:
                rgba: app.panel
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [dp(18)]
        Label:
            text: "PROGRESO"
            color: app.muted
            font_size: "11sp"
            bold: True
            size_hint_y: None
            height: dp(20)
            halign: "left"
            text_size: self.size
        ProgressBar:
            max: 100
            value: root.progress
            size_hint_y: None
            height: dp(8)
        Label:
            text: root.status
            color: app.text
            font_size: "13sp"
            halign: "left"
            valign: "middle"
            text_size: self.size
        Label:
            text: "Los archivos se guardan en la carpeta privada de la aplicación."
            color: app.muted
            font_size: "11sp"
            halign: "left"
            valign: "top"
            text_size: self.size
    Widget:
    Label:
        text: "Utiliza únicamente enlaces cuyo contenido tengas derecho a descargar."
        color: app.muted
        font_size: "10sp"
        size_hint_y: None
        height: dp(28)
"""

class Root(BoxLayout):
    status = StringProperty("Listo para descargar.")
    progress = NumericProperty(0)
    busy = False

    def start_download(self):
        if self.busy:
            return
        url = self.ids.url_input.text.strip()
        if not url.startswith(("https://", "http://")):
            self.status = "Introduce una URL válida."
            return
        self.busy = True
        mode = self.ids.mode_spinner.text
        self.ids.url_input.disabled = True
        self.ids.mode_spinner.disabled = True
        self.status = "Preparando descarga..."
        self.progress = 0
        threading.Thread(target=self._download, args=(url, mode), daemon=True).start()

    def _download(self, url, mode):
        app = App.get_running_app()
        out_dir = app.download_dir
        os.makedirs(out_dir, exist_ok=True)
        output = io.StringIO()

        def hook(data):
            if data.get("status") == "downloading":
                total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
                done = data.get("downloaded_bytes", 0)
                pct = done / total * 100 if total else 0
                Clock.schedule_once(partial(self._set_progress, pct, "Descargando..."), 0)
            elif data.get("status") == "finished":
                Clock.schedule_once(partial(self._set_progress, 100, "Procesando archivo..."), 0)

        opts = {
            "outtmpl": os.path.join(out_dir, "%(title).100s.%(ext)s"),
            "noplaylist": True,
            "progress_hooks": [hook],
            "quiet": True,
            "no_warnings": True,
            "format": "bv*+ba/b",
            "merge_output_format": "mp4",
            "outtmpl_na_placeholder": "archivo",
        }

        if mode == "Vídeo (hasta 720p)":
            opts["format"] = "bv*[height<=720]+ba/b[height<=720]/b[height<=720]"
        elif mode == "Solo audio (MP3)":
            opts["format"] = "ba/b"
            opts["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }]

        opts["outtmpl"] = os.path.join(out_dir, "%(title).100s.%(ext)s")

        try:
            with YoutubeDL(opts) as ydl:
                ydl._out_files.out = output
                ydl._out_files.error = output
                ydl._out_files.screen = output
                ydl._out_files.console = output
                result = ydl.download([url])
            if result != 0:
                raise RuntimeError("yt-dlp terminó con código " + str(result))
            Clock.schedule_once(partial(self._finish, "Descarga completada. Carpeta: " + out_dir), 0)
        except Exception:
            error = traceback.format_exc()
            try:
                with open(os.path.join(out_dir, "error.log"), "w", encoding="utf-8") as file:
                    file.write(error + "\n\n" + output.getvalue())
            except Exception:
                pass
            msg = error.strip().splitlines()[-1][:180]
            Clock.schedule_once(partial(self._finish, "Error: " + msg), 0)

    def _set_progress(self, pct, message, *_):
        self.progress = max(0, min(100, pct))
        self.status = message

    def _finish(self, message, *_):
        self.status = message
        self.busy = False
        self.ids.url_input.disabled = False
        self.ids.mode_spinner.disabled = False

class DownloadVideoApp(App):
    bg = get_color_from_hex("#071321")
    panel = get_color_from_hex("#10263A")
    input_bg = get_color_from_hex("#18364F")
    blue = get_color_from_hex("#83D5FF")
    text = get_color_from_hex("#EAF7FF")
    muted = get_color_from_hex("#9AB6C9")
    button_text = get_color_from_hex("#071321")

    def build(self):
        self.title = "Download Video"
        self.download_dir = os.path.join(self.user_data_dir, "downloads")
        os.makedirs(self.download_dir, exist_ok=True)
        Builder.load_string(KV)
        return Root()

if __name__ == "__main__":
    DownloadVideoApp().run()
