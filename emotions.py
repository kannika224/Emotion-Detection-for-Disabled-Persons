import cv2
import numpy as np
import time
from datetime import datetime
import pygame
import requests
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import sys
import os
from PIL import Image, ImageTk
import json


class AlertSystem:
    def __init__(self):
        self.alert_history = []
        
    def send_telegram_alert(self, emotion, confidence):
        """
        Send Telegram alert with YOUR credentials
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # YOUR CREDENTIALS - PRE-CONFIGURED
            BOT_TOKEN = "7839281150:AAGsKL0eZZCUnFr45ud3p7r1CYEb3KUvBlY"
            CHAT_ID = "5858177882"
                
            message = f"""
🚨 **WHEELCHAIR USER ALERT!** 🚨

**Emotion Detected:** {emotion}
**Confidence Level:** {confidence:.0%}
**Time:** {timestamp}
**Location:** Dining Area

🆘 **PLEASE CHECK IMMEDIATELY!** 🆘
            """
            
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
            
            data = {
                'chat_id': CHAT_ID,
                'text': message,
                'parse_mode': 'Markdown'
            }
            
            print("📢 Sending Telegram alert...")
            response = requests.post(url, data=data, timeout=10)
            
            if response.status_code == 200:
                print("✅ Telegram alert sent successfully!")
                return True
            else:
                print(f"❌ Telegram failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Telegram error: {e}")
            return False

    def send_multiple_alerts(self, emotion, confidence):
        """
        Send alerts via Telegram
        """
        print("\n" + "="*60)
        print("🚨 SENDING EMERGENCY ALERT VIA TELEGRAM!")
        print("="*60)
        
        # Send Telegram alert
        alert_sent = self.send_telegram_alert(emotion, confidence)
        
        if alert_sent:
            print("✅ Family members notified via Telegram!")
        else:
            print("❌ Failed to send Telegram alert")
        
        # Log the alert
        self.alert_history.append({
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'emotion': emotion,
            'confidence': confidence,
            'success': alert_sent
        })
        
        return alert_sent

class EmotionDetector:
    def __init__(self, app_instance):
        self.app = app_instance
        # Load face detection model
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        self.emotion_labels = ['Angry', 'Disgust', 'Fear', 'Happy', 'Neutral', 'Sad', 'Surprise']
        self.negative_emotions = ['Angry', 'Sad', 'Fear', 'Disgust']
        
        # Alert system
        self.negative_count = 0
        self.alert_threshold = 3
        self.last_alert_time = 0
        
        # Initialize alert system
        self.alert_system = AlertSystem()
        
        # Load alert sound
        self.load_alert_sound()

    def load_alert_sound(self):
        """Create alert sound using pygame"""
        try:
            sample_rate = 44100
            duration = 0.5
            frequency = 800
            
            frames = int(sample_rate * duration)
            arr = np.sin(2 * np.pi * frequency * np.linspace(0, duration, frames))
            stereo_arr = np.column_stack((arr, arr))
            sound_array = (stereo_arr * 32767).astype(np.int16)
            self.alert_sound = pygame.sndarray.make_sound(sound_array)
            print("✅ Alert sound loaded successfully")
        except Exception as e:
            print(f"⚠️ Sound initialization: {e}")
            self.alert_sound = None

    def detect_emotion_improved(self, face_roi):
        """Improved emotion detection using facial features analysis"""
        try:
            gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
            gray = cv2.resize(gray, (48, 48))
            
            h, w = gray.shape

            # Define regions of interest
            left_eye_region = gray[max(0,10):min(h,20), max(0,10):min(w,20)]
            right_eye_region = gray[max(0,10):min(h,20), max(0,28):min(w,38)]
            mouth_region = gray[max(0,30):min(h,45), max(0,15):min(w,33)]
            eyebrow_region = gray[max(0,5):min(h,15), max(0,10):min(w,38)]

            # Calculate features
            eye_brightness = (np.mean(left_eye_region) + np.mean(right_eye_region)) / 2
            mouth_openness = np.std(mouth_region) if mouth_region.size > 0 else 0
            eyebrow_tension = np.std(eyebrow_region) if eyebrow_region.size > 0 else 0
            face_symmetry = abs(np.mean(gray[:, :w//2]) - np.mean(gray[:, w//2:]))

            # Emotion detection logic
            if mouth_openness > 45 and eye_brightness > 100:
                return "Happy", 0.85
            elif mouth_openness < 25 and eyebrow_tension > 35 and eye_brightness < 80:
                return "Angry", 0.75
            elif eye_brightness < 70 and mouth_openness < 20:
                return "Sad", 0.80
            elif mouth_openness > 55:
                return "Surprise", 0.70
            elif eyebrow_tension > 40 and face_symmetry > 15:
                return "Fear", 0.65
            elif eye_brightness < 60:
                return "Tired", 0.60
            else:
                return "Neutral", 0.55
                
        except Exception as e:
            return "Neutral", 0.5

    def play_alert_sound(self):
        """Play emergency alert sound"""
        try:
            print("🔊 PLAYING EMERGENCY ALERT SOUND!")
            
            if self.alert_sound:
                for i in range(3):
                    self.alert_sound.play()
                    time.sleep(0.5)
            
            for i in range(3):
                print('\a')
                time.sleep(0.3)
                
        except Exception as e:
            print(f"Sound error: {e}")

    def check_emotion_alert(self, emotion, confidence):
        """Check if alert should be triggered and send notifications"""
        if emotion in self.negative_emotions and confidence > 0.6:
            self.negative_count += 1
            self.app.update_negative_count(self.negative_count)
            print(f"⚠️ Negative emotion: {emotion} (count: {self.negative_count}/{self.alert_threshold})")
        else:
            self.negative_count = max(0, self.negative_count - 0.5)
            self.app.update_negative_count(self.negative_count)
        
        if self.negative_count >= self.alert_threshold:
            print(f"\n🎯 ALERT THRESHOLD REACHED! Sending Telegram alert...")
            
            # Send Telegram alert
            alert_sent = self.alert_system.send_multiple_alerts(emotion, confidence)
            
            if alert_sent:
                self.play_alert_sound()
                self.app.show_alert_notification(emotion, confidence)
            
            self.negative_count = 0
            self.app.update_negative_count(self.negative_count)
            return True
        return False

class WheelchairEmotionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Wheelchair Emotion Alert System - READY TO USE")
        self.root.geometry("1000x700")
        self.root.configure(bg='#2c3e50')
        
        # Initialize variables
        self.is_monitoring = False
        self.cap = None
        self.detector = None
        
        # Setup GUI
        self.setup_gui()
        
        # Initialize pygame for sound
        pygame.mixer.init()
        
        # Show welcome message
        self.show_welcome_message()
        
    def show_welcome_message(self):
        """Show welcome message with configured credentials"""
        messagebox.showinfo(
            "Ready to Use! 🎯", 
            "✅ TELEGRAM CREDENTIALS PRE-CONFIGURED!\n\n"
            "Bot Token: 7839281150:AAGsKL0eZZCUnFr45ud3p7r1CYEb3KUvBlY\n"
            "Chat ID: 5858177882\n\n"
            "Click 'START MONITORING' to begin!\n"
            "Alerts will automatically send to your Telegram."
        )
        
    def setup_gui(self):
        """Setup the graphical user interface"""
        # Header
        header_frame = tk.Frame(self.root, bg='#34495e', height=80)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(header_frame, text="🚑 Wheelchair Emotion Alert System - READY", 
                              font=('Arial', 18, 'bold'), fg='white', bg='#34495e')
        title_label.pack(pady=20)
        
        # Status indicator
        self.telegram_status = tk.Label(header_frame, text="✅ TELEGRAM: CONFIGURED", 
                                       font=('Arial', 10, 'bold'), fg='#27ae60', bg='#34495e')
        self.telegram_status.pack()
        
        # Main content frame
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left frame - Video feed
        left_frame = tk.Frame(main_frame, bg='#34495e', width=600)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Video label
        self.video_label = tk.Label(left_frame, bg='black', text="Camera Feed\n[Click START to begin]")
        self.video_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Right frame - Controls and info
        right_frame = tk.Frame(main_frame, bg='#34495e', width=300)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 0))
        right_frame.pack_propagate(False)
        
        # Control buttons
        control_frame = tk.Frame(right_frame, bg='#34495e')
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.start_btn = tk.Button(control_frame, text="START MONITORING", 
                                  font=('Arial', 12, 'bold'), bg='#27ae60', fg='white',
                                  command=self.start_monitoring, width=20, height=2)
        self.start_btn.pack(pady=5)
        
        self.stop_btn = tk.Button(control_frame, text="STOP MONITORING", 
                                 font=('Arial', 12, 'bold'), bg='#e74c3c', fg='white',
                                 command=self.stop_monitoring, width=20, height=2, state=tk.DISABLED)
        self.stop_btn.pack(pady=5)
        
        # Status frame
        status_frame = tk.Frame(right_frame, bg='#34495e')
        status_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Status indicators
        self.status_label = tk.Label(status_frame, text="🔴 SYSTEM OFFLINE", 
                                    font=('Arial', 12, 'bold'), fg='#e74c3c', bg='#34495e')
        self.status_label.pack(pady=5)
        
        # Emotion display
        self.emotion_label = tk.Label(status_frame, text="Current Emotion: --", 
                                     font=('Arial', 14, 'bold'), fg='white', bg='#34495e')
        self.emotion_label.pack(pady=5)
        
        self.confidence_label = tk.Label(status_frame, text="Confidence: --", 
                                       font=('Arial', 12), fg='white', bg='#34495e')
        self.confidence_label.pack(pady=2)
        
        # Negative count progress
        self.negative_frame = tk.Frame(status_frame, bg='#34495e')
        self.negative_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(self.negative_frame, text="Alert Progress:", 
                font=('Arial', 10, 'bold'), fg='white', bg='#34495e').pack(anchor=tk.W)
        
        self.negative_progress = ttk.Progressbar(self.negative_frame, orient=tk.HORIZONTAL, 
                                               length=250, maximum=3, mode='determinate')
        self.negative_progress.pack(pady=5)
        
        self.negative_text = tk.Label(self.negative_frame, text="0/3", 
                                     font=('Arial', 10), fg='white', bg='#34495e')
        self.negative_text.pack()
        
        # Alert history
        history_frame = tk.Frame(right_frame, bg='#34495e')
        history_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(history_frame, text="Alert History:", 
                font=('Arial', 12, 'bold'), fg='white', bg='#34495e').pack(anchor=tk.W)
        
        self.history_text = scrolledtext.ScrolledText(history_frame, height=10, width=35,
                                                     bg='#2c3e50', fg='white', font=('Arial', 9))
        self.history_text.pack(fill=tk.BOTH, expand=True, pady=5)
        self.history_text.config(state=tk.DISABLED)
        
    def start_monitoring(self):
        """Start the emotion monitoring system"""
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                # Try alternative camera indices
                for i in [1, 2]:
                    self.cap = cv2.VideoCapture(i)
                    if self.cap.isOpened():
                        break
                else:
                    messagebox.showerror("Error", "Cannot access webcam. Please check your camera connection.")
                    return
            
            self.detector = EmotionDetector(self)
            self.is_monitoring = True
            
            # Update UI
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.status_label.config(text="🟢 MONITORING ACTIVE", fg='#27ae60')
            
            # Start video processing in separate thread
            self.video_thread = threading.Thread(target=self.process_video, daemon=True)
            self.video_thread.start()
            
            self.add_to_history("System started - Monitoring active")
            self.add_to_history("✅ Telegram alerts: ENABLED")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start monitoring: {str(e)}")
    
    def stop_monitoring(self):
        """Stop the emotion monitoring system"""
        self.is_monitoring = False
        if self.cap:
            self.cap.release()
            self.cap = None
        
        # Update UI
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_label.config(text="🔴 SYSTEM OFFLINE", fg='#e74c3c')
        self.emotion_label.config(text="Current Emotion: --")
        self.confidence_label.config(text="Confidence: --")
        self.video_label.config(image='', text="Camera Feed\n[Click START to begin]")
        
        self.add_to_history("System stopped")
    
    def process_video(self):
        """Process video frames for emotion detection"""
        while self.is_monitoring and self.cap:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.detector.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(30, 30)
            )
            
            current_emotion = "No Face"
            current_confidence = 0.0
            
            for (x, y, w, h) in faces:
                face_roi = frame[y:y+h, x:x+w]
                
                emotion, confidence = self.detector.detect_emotion_improved(face_roi)
                current_emotion = emotion
                current_confidence = confidence
                
                # Check for alert
                alert_triggered = self.detector.check_emotion_alert(emotion, confidence)
                
                # Draw UI on frame
                if alert_triggered:
                    color = (0, 0, 255)  # Red for alert
                    alert_text = "ALERT SENT!"
                elif emotion in self.detector.negative_emotions:
                    color = (0, 165, 255)  # Orange for negative
                    alert_text = "NEGATIVE"
                else:
                    color = (0, 255, 0)  # Green for positive
                    alert_text = "NORMAL"
                
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                text = f"{emotion} ({confidence:.2f})"
                cv2.putText(frame, text, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                cv2.putText(frame, alert_text, (x, y+h+25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            # Update emotion display in GUI thread
            self.root.after(0, self.update_emotion_display, current_emotion, current_confidence)
            
            # Convert frame for display in GUI
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            img = img.resize((600, 400), Image.Resampling.LANCZOS)
            img_tk = ImageTk.PhotoImage(image=img)
            
            # Update video label in GUI thread
            self.root.after(0, self.update_video_display, img_tk)
            
            time.sleep(0.03)  # Control frame rate
    
    def update_video_display(self, img_tk):
        """Update the video display in the GUI"""
        self.video_label.configure(image=img_tk)
        self.video_label.image = img_tk
    
    def update_emotion_display(self, emotion, confidence):
        """Update emotion information in the GUI"""
        if emotion != "No Face":
            self.emotion_label.config(text=f"Current Emotion: {emotion}")
            self.confidence_label.config(text=f"Confidence: {confidence:.2f}")
        else:
            self.emotion_label.config(text="Current Emotion: --")
            self.confidence_label.config(text="Confidence: --")
    
    def update_negative_count(self, count):
        """Update negative emotion count progress bar"""
        self.negative_progress['value'] = count
        self.negative_text.config(text=f"{count:.1f}/3")
    
    def show_alert_notification(self, emotion, confidence):
        """Show alert notification in the GUI"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        alert_msg = f"🚨 ALERT SENT! {emotion} detected (Confidence: {confidence:.2f})"
        
        self.add_to_history(f"[{timestamp}] {alert_msg}")
        
        # Flash the window and play sound
        self.root.bell()
        self.root.focus_force()
        
        # Show popup notification
        messagebox.showwarning("ALERT SENT!", f"Telegram alert sent for {emotion} emotion!")
    
    def add_to_history(self, message):
        """Add message to alert history"""
        self.history_text.config(state=tk.NORMAL)
        self.history_text.insert(tk.END, f"{message}\n")
        self.history_text.see(tk.END)
        self.history_text.config(state=tk.DISABLED)
    
    def on_closing(self):
        """Handle application closing"""
        self.stop_monitoring()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = WheelchairEmotionApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()