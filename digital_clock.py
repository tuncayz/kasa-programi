"""
Digital Clock with Multiple Time Zones
"""
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QComboBox, QPushButton, QGridLayout, QFrame)
from PyQt5.QtCore import QTimer, QDateTime, Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor
from datetime import datetime
import pytz

class DigitalClock(QWidget):
    """Digital clock displaying multiple time zones"""
    
    def __init__(self):
        super().__init__()
        self.time_zones = {
            'Türkiye (İstanbul)': 'Europe/Istanbul',
            'Londra (GMT)': 'Europe/London',
            'New York (EST)': 'America/New_York',
            'Los Angeles (PST)': 'America/Los_Angeles',
            'Tokyo (JST)': 'Asia/Tokyo',
            'Sydney (AEDT)': 'Australia/Sydney',
            'Dubai (GST)': 'Asia/Dubai',
            'Singapore (SGT)': 'Asia/Singapore',
            'Hong Kong (HKT)': 'Asia/Hong_Kong',
            'Bangkok (ICT)': 'Asia/Bangkok',
            'UTC': 'UTC',
        }
        
        self.clock_labels = {}
        self.init_ui()
        
        # Timer to update time
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)  # Update every second
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Dijital Saat - Saat Dilimleri')
        self.setGeometry(100, 100, 800, 600)
        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QLabel {
                color: #00ff00;
                font-family: 'Courier New';
            }
            QPushButton {
                background-color: #0d47a1;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1565c0;
            }
        """)
        
        main_layout = QVBoxLayout()
        
        # Title
        title = QLabel('⏰ Dünya Saat Dilimleri')
        title_font = QFont('Arial', 24, QFont.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)
        
        # Grid for time zones
        grid = QGridLayout()
        grid.setSpacing(15)
        
        row = 0
        col = 0
        
        for city, tz in self.time_zones.items():
            # Create frame for each timezone
            frame = QFrame()
            frame.setStyleSheet("""
                QFrame {
                    border: 2px solid #00ff00;
                    border-radius: 8px;
                    background-color: #2a2a2a;
                    padding: 10px;
                }
            """)
            
            frame_layout = QVBoxLayout()
            
            # City name
            city_label = QLabel(city)
            city_font = QFont('Arial', 12, QFont.Bold)
            city_label.setFont(city_font)
            city_label.setAlignment(Qt.AlignCenter)
            city_label.setStyleSheet("color: #00ff00;")
            frame_layout.addWidget(city_label)
            
            # Time display
            time_label = QLabel('00:00:00')
            time_font = QFont('Courier New', 20, QFont.Bold)
            time_label.setFont(time_font)
            time_label.setAlignment(Qt.AlignCenter)
            time_label.setStyleSheet("color: #00ff00; background-color: #1a1a1a; padding: 10px; border-radius: 4px;")
            frame_layout.addWidget(time_label)
            
            # Date display
            date_label = QLabel('00/00/0000')
            date_font = QFont('Arial', 10)
            date_label.setFont(date_font)
            date_label.setAlignment(Qt.AlignCenter)
            date_label.setStyleSheet("color: #00ffff;")
            frame_layout.addWidget(date_label)
            
            frame.setLayout(frame_layout)
            grid.addWidget(frame, row, col)
            
            self.clock_labels[tz] = {
                'time': time_label,
                'date': date_label,
                'city': city
            }
            
            col += 1
            if col >= 3:  # 3 columns
                col = 0
                row += 1
        
        main_layout.addLayout(grid)
        
        # Control buttons
        button_layout = QHBoxLayout()
        
        refresh_btn = QPushButton('🔄 Yenile')
        refresh_btn.clicked.connect(self.update_time)
        button_layout.addWidget(refresh_btn)
        
        clear_btn = QPushButton('🗑️ Temizle')
        clear_btn.clicked.connect(self.clear_display)
        button_layout.addWidget(clear_btn)
        
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
        self.update_time()
    
    def update_time(self):
        """Update all clock displays"""
        for tz, labels in self.clock_labels.items():
            try:
                # Get current time in timezone
                tz_obj = pytz.timezone(tz)
                now = datetime.now(tz_obj)
                
                # Format time and date
                time_str = now.strftime('%H:%M:%S')
                date_str = now.strftime('%d/%m/%Y')
                day_name = now.strftime('%A')
                
                # Update labels
                labels['time'].setText(time_str)
                labels['date'].setText(f"{date_str} ({day_name[:3]})")
                
                # Change color based on current hour
                hour = now.hour
                if 6 <= hour < 12:
                    color = "#ffaa00"  # Morning - orange
                elif 12 <= hour < 18:
                    color = "#00ff00"  # Afternoon - green
                elif 18 <= hour < 21:
                    color = "#ff6600"  # Evening - orange-red
                else:
                    color = "#0088ff"  # Night - blue
                
                labels['time'].setStyleSheet(f"color: {color}; background-color: #1a1a1a; padding: 10px; border-radius: 4px;")
                labels['date'].setStyleSheet(f"color: {color};")
                
            except Exception as e:
                print(f"Error updating {tz}: {e}")
    
    def clear_display(self):
        """Clear all displays"""
        for labels in self.clock_labels.values():
            labels['time'].setText('--:--:--')
            labels['date'].setText('--/--/----')

class ClockWindow(QWidget):
    """Standalone clock window"""
    
    def __init__(self):
        super().__init__()
        self.clock = DigitalClock()
        self.clock.show()

if __name__ == '__main__':
    from PyQt5.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    window = ClockWindow()
    sys.exit(app.exec_())
