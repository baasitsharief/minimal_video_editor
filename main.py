import sys
import os
import subprocess
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QPushButton, QLabel, QFileDialog, 
                               QSlider, QLineEdit, QMessageBox, QStyle)
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtCore import Qt, QUrl

def format_time(ms):
    """Format ms into HH:MM:SS.mmm"""
    s = ms / 1000.0
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"

class MinimalVideoEditor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Minimal Video Editor")
        self.resize(800, 700)
        
        # Apply dark theme using Qt Style Sheets
        self.setStyleSheet("""
            QMainWindow { background-color: #1e1e1e; }
            QLabel { color: #ffffff; font-size: 14px; }
            QPushButton { 
                background-color: #3a3a3a; 
                color: #ffffff; 
                border: none; 
                padding: 8px 16px; 
                border-radius: 4px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #505050; }
            QPushButton:disabled { background-color: #2a2a2a; color: #777777; }
            QLineEdit { 
                background-color: #2d2d2d; 
                color: #ffffff; 
                border: 1px solid #555555; 
                padding: 4px; 
                border-radius: 4px; 
                font-size: 14px;
            }
            QSlider::groove:horizontal {
                border: 1px solid #bbb;
                background: white;
                height: 6px;
                border-radius: 3px;
            }
            QSlider::sub-page:horizontal {
                background: #0078D7;
                border: 1px solid #777;
                height: 6px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #ffffff;
                border: 1px solid #777;
                width: 14px;
                margin-top: -5px;
                margin-bottom: -5px;
                border-radius: 7px;
            }
            .title { font-size: 24px; font-weight: bold; }
        """)

        self.input_file = None
        self.duration_ms = 0

        # Central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # Title and file selection
        top_layout = QHBoxLayout()
        title_label = QLabel("Trim Video")
        title_label.setProperty("class", "title")
        self.btn_select = QPushButton("Select Video")
        self.btn_select.clicked.connect(self.select_video)
        self.lbl_file = QLabel("No file selected")
        self.lbl_file.setStyleSheet("color: #aaaaaa;")
        
        top_layout.addWidget(title_label)
        top_layout.addStretch()
        top_layout.addWidget(self.btn_select)
        top_layout.addWidget(self.lbl_file)
        main_layout.addLayout(top_layout)

        # Video Player
        self.video_widget = QVideoWidget()
        self.video_widget.setMinimumHeight(400)
        main_layout.addWidget(self.video_widget, stretch=1)

        self.media_player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.media_player.setAudioOutput(self.audio_output)
        self.media_player.setVideoOutput(self.video_widget)

        self.media_player.positionChanged.connect(self.position_changed)
        self.media_player.durationChanged.connect(self.duration_changed)

        # Controls layout
        controls_layout = QHBoxLayout()
        
        self.btn_play_pause = QPushButton()
        self.btn_play_pause.setIcon(self.style().standardIcon(QStyle.SP_MediaPlay))
        self.btn_play_pause.clicked.connect(self.toggle_play_pause)
        self.btn_play_pause.setEnabled(False)
        
        self.btn_mute = QPushButton()
        self.btn_mute.setIcon(self.style().standardIcon(QStyle.SP_MediaVolume))
        self.btn_mute.clicked.connect(self.toggle_mute)
        self.btn_mute.setEnabled(False)

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 0)
        self.slider.sliderMoved.connect(self.set_position)
        self.slider.setEnabled(False)

        self.lbl_time = QLabel("00:00:00.000 / 00:00:00.000")
        self.lbl_time.setMinimumWidth(180)
        self.lbl_time.setAlignment(Qt.AlignCenter)

        controls_layout.addWidget(self.btn_play_pause)
        controls_layout.addWidget(self.btn_mute)
        controls_layout.addWidget(self.slider)
        controls_layout.addWidget(self.lbl_time)
        
        main_layout.addLayout(controls_layout)

        # Trimming tools
        trim_layout = QVBoxLayout()
        
        set_times_layout = QHBoxLayout()
        self.btn_set_start = QPushButton("Set Start Time")
        self.btn_set_start.clicked.connect(self.set_start_time)
        self.btn_set_end = QPushButton("Set End Time")
        self.btn_set_end.clicked.connect(self.set_end_time)
        self.btn_set_start.setEnabled(False)
        self.btn_set_end.setEnabled(False)
        set_times_layout.addWidget(self.btn_set_start)
        set_times_layout.addWidget(self.btn_set_end)
        
        trim_layout.addLayout(set_times_layout)

        inputs_layout = QHBoxLayout()
        inputs_layout.addWidget(QLabel("Start:"))
        self.ent_start = QLineEdit("00:00:00.000")
        inputs_layout.addWidget(self.ent_start)
        
        inputs_layout.addWidget(QLabel("End:"))
        self.ent_end = QLineEdit("00:00:00.000")
        inputs_layout.addWidget(self.ent_end)
        
        trim_layout.addLayout(inputs_layout)

        self.btn_trim = QPushButton("Trim and Save")
        self.btn_trim.setStyleSheet("background-color: #2b7a0b; font-weight: bold;")
        self.btn_trim.clicked.connect(self.trim_video)
        
        trim_layout.addWidget(self.btn_trim)
        main_layout.addLayout(trim_layout)

    def select_video(self):
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select a Video", "", "Video Files (*.mp4 *.avi *.mkv *.mov *.webm);;All Files (*)"
        )
        if filename:
            self.input_file = filename
            self.lbl_file.setText(os.path.basename(filename))
            self.lbl_file.setStyleSheet("color: #ffffff;")
            
            self.media_player.setSource(QUrl.fromLocalFile(filename))
            self.btn_play_pause.setEnabled(True)
            self.btn_mute.setEnabled(True)
            self.slider.setEnabled(True)
            self.btn_set_start.setEnabled(True)
            self.btn_set_end.setEnabled(True)
            
            # Start paused initially so user can see first frame and decide to play
            self.media_player.pause()
            self.btn_play_pause.setIcon(self.style().standardIcon(QStyle.SP_MediaPlay))

    def toggle_play_pause(self):
        if self.media_player.playbackState() == QMediaPlayer.PlayingState:
            self.media_player.pause()
            self.btn_play_pause.setIcon(self.style().standardIcon(QStyle.SP_MediaPlay))
        else:
            self.media_player.play()
            self.btn_play_pause.setIcon(self.style().standardIcon(QStyle.SP_MediaPause))

    def toggle_mute(self):
        is_muted = self.audio_output.isMuted()
        self.audio_output.setMuted(not is_muted)
        if not is_muted:
            self.btn_mute.setIcon(self.style().standardIcon(QStyle.SP_MediaVolumeMuted))
        else:
            self.btn_mute.setIcon(self.style().standardIcon(QStyle.SP_MediaVolume))

    def position_changed(self, position):
        # Prevent slider updates while user is dragging
        if not self.slider.isSliderDown():
            self.slider.setValue(position)
        self.update_time_label(position)

    def duration_changed(self, duration):
        self.duration_ms = duration
        self.slider.setRange(0, duration)
        self.ent_end.setText(format_time(duration))
        self.update_time_label(self.slider.value())

    def set_position(self, position):
        self.media_player.setPosition(position)

    def update_time_label(self, current_ms):
        current_fmt = format_time(current_ms)
        total_fmt = format_time(self.duration_ms)
        self.lbl_time.setText(f"{current_fmt} / {total_fmt}")

    def set_start_time(self):
        current_time = self.media_player.position()
        self.ent_start.setText(format_time(current_time))

    def set_end_time(self):
        current_time = self.media_player.position()
        self.ent_end.setText(format_time(current_time))

    def trim_video(self):
        if not self.input_file:
            QMessageBox.critical(self, "Error", "Please select a video file first.")
            return

        start_time = self.ent_start.text()
        end_time = self.ent_end.text()

        if not start_time or not end_time:
            QMessageBox.critical(self, "Error", "Please provide both start and end times.")
            return

        file_path, file_extension = os.path.splitext(self.input_file)
        output_file = f"{file_path}_trimmed{file_extension}"

        command = [
            "ffmpeg",
            "-y",
            "-ss", start_time,
            "-to", end_time,
            "-i", self.input_file,
            output_file
        ]

        try:
            self.btn_trim.setEnabled(False)
            self.btn_trim.setText("Trimming...")
            QApplication.processEvents()
            
            result = subprocess.run(command, capture_output=True, text=True)
            
            self.btn_trim.setEnabled(True)
            self.btn_trim.setText("Trim and Save")
            
            if result.returncode == 0:
                QMessageBox.information(self, "Success", f"Video trimmed successfully!\nSaved to: {os.path.basename(output_file)}")
            else:
                QMessageBox.critical(self, "FFmpeg Error", f"An error occurred:\n{result.stderr}")
                
        except FileNotFoundError:
            QMessageBox.critical(self, "Error", "FFmpeg not found. Please ensure ffmpeg is installed and added to your system PATH.")
            self.btn_trim.setEnabled(True)
            self.btn_trim.setText("Trim and Save")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            self.btn_trim.setEnabled(True)
            self.btn_trim.setText("Trim and Save")


def main():
    app = QApplication(sys.argv)
    editor = MinimalVideoEditor()
    editor.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
