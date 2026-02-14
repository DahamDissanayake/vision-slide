import cv2
import numpy as np
import pyautogui
import time
import customtkinter as ctk
from PIL import Image, ImageTk
import threading

# Configuration
CONFIG = {
    'THRESHOLD': 60,      # Pixel movement threshold
    'COOLDOWN': 1.5,      # Seconds between triggers
    'MIN_AREA': 8000      # Minimum contour area (Increased to filter smaller noise)
}

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class VisionSlideApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("VisionSlide v2.1 - Motion Controller")
        self.geometry("1000x800")

        # Initialize Video Capture
        self.cap = cv2.VideoCapture(0)
        
        # Background Subtractor (Adjusted parameters for better motion detection)
        # history=500: Learns background over time
        # varThreshold=25: Higher threshold to ignore subtle lighting changes
        # detectShadows=True: We will filter shadows out later
        self.fgbg = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=25, detectShadows=True)

        # State Variables
        self.is_running = False
        self.prev_y = None
        self.last_trigger_time = 0
        self.current_action = ""
        self.action_display_timer = 0
        self.current_frame = None

        self.create_widgets()

        # Start Video Loop
        self.delay = 15
        self.update_video()

    def create_widgets(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Title Frame
        self.header_frame = ctk.CTkFrame(self)
        self.header_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        self.title_label = ctk.CTkLabel(self.header_frame, text="VisionSlide Controller", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=10)

        self.status_var = ctk.StringVar(value="Status: PAUSED")
        self.status_label = ctk.CTkLabel(self.header_frame, textvariable=self.status_var, font=ctk.CTkFont(size=16, weight="bold"), text_color="red")
        self.status_label.pack(pady=5)

        self.instr_label = ctk.CTkLabel(self.header_frame, text="1. Ensure static background\n2. Press 'Start Control' and move hand UP/DOWN")
        self.instr_label.pack(pady=5)

        # Video Frame
        self.video_frame = ctk.CTkFrame(self)
        self.video_frame.grid(row=1, column=0, padx=20, pady=10)
        
        self.canvas = ctk.CTkCanvas(self.video_frame, width=640, height=480, bg="black", highlightthickness=0)
        self.canvas.pack(padx=5, pady=5)

        # Controls Frame
        self.controls_frame = ctk.CTkFrame(self)
        self.controls_frame.grid(row=2, column=0, padx=20, pady=20, sticky="ew")

        # Start/Stop Button (Centered)
        self.btn_toggle = ctk.CTkButton(self.controls_frame, text="Start Control", command=self.toggle_control, fg_color="green", hover_color="darkgreen", height=50, font=ctk.CTkFont(size=16, weight="bold"))
        self.btn_toggle.pack(expand=True, padx=20, pady=10)

        self.bind('<q>', lambda e: self.on_closing())

    def toggle_control(self):
        self.is_running = not self.is_running
        if self.is_running:
            self.status_var.set("Status: ACTIVE (Gestures Enabled)")
            self.status_label.configure(text_color="#00FF00")
            self.btn_toggle.configure(text="Stop Control", fg_color="red", hover_color="darkred")
            # Reset background model when starting to ensure clean state
            self.fgbg = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=25, detectShadows=True)
        else:
            self.status_var.set("Status: PAUSED")
            self.status_label.configure(text_color="red")
            self.btn_toggle.configure(text="Start Control", fg_color="green", hover_color="darkgreen")

    def update_video(self):
        ret, frame = self.cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            self.current_frame = frame.copy()
            display_frame = frame.copy()

            # --- Motion Detection Logic ---
            # 1. Apply Background Subtraction
            fgmask = self.fgbg.apply(frame)

            # 2. Filter Shadows (MOG2 marks shadows as gray 127, motion as white 255)
            # We only want hard motion (255)
            _, fgmask = cv2.threshold(fgmask, 250, 255, cv2.THRESH_BINARY)

            # 3. Clean up noise
            kernel = np.ones((5,5), np.uint8)
            fgmask = cv2.morphologyEx(fgmask, cv2.MORPH_OPEN, kernel) # Remove small dots
            fgmask = cv2.morphologyEx(fgmask, cv2.MORPH_DILATE, kernel) # Bolster main object

            # 4. Find Contours
            contours, _ = cv2.findContours(fgmask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            if contours:
                # Find largest contour (The Hand)
                largest_contour = max(contours, key=cv2.contourArea)
                
                if cv2.contourArea(largest_contour) > CONFIG['MIN_AREA']:
                    # Draw Convex Hull (The polygon around the hand)
                    hull = cv2.convexHull(largest_contour)
                    cv2.drawContours(display_frame, [hull], -1, (0, 255, 0), 2)

                    # Get Centroid
                    M = cv2.moments(largest_contour)
                    if M["m00"] != 0:
                        cx = int(M["m10"] / M["m00"])
                        cy = int(M["m01"] / M["m00"])

                        # Visual Feedback: Tracking Dot
                        cv2.circle(display_frame, (cx, cy), 15, (0, 0, 255), -1)

                        # Gesture Recognition (Only if Running)
                        if self.is_running:
                            current_time = time.time()
                            if self.prev_y is not None:
                                dy = self.prev_y - cy
                                
                                if current_time - self.last_trigger_time > CONFIG['COOLDOWN']:
                                    if dy > CONFIG['THRESHOLD']:
                                        # SCROLL UP
                                        pyautogui.press('up')
                                        self.current_action = "SCROLL UP"
                                        self.last_trigger_time = current_time
                                        self.action_display_timer = time.time()
                                    elif dy < -CONFIG['THRESHOLD']:
                                        # SCROLL DOWN
                                        pyautogui.press('down')
                                        self.current_action = "SCROLL DOWN"
                                        self.last_trigger_time = current_time
                                        self.action_display_timer = time.time()
                            
                            self.prev_y = cy
                else:
                    self.prev_y = None
            else:
                self.prev_y = None

            # Display Action Text
            if time.time() - self.action_display_timer < 1.0:
                cv2.putText(display_frame, self.current_action, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            # --- CustomTkinter Display ---
            cv2image = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv2image)
            imgtk = ImageTk.PhotoImage(image=img)
            
            self.canvas.create_image(0, 0, anchor="nw", image=imgtk)
            self.canvas.image = imgtk

        self.after(self.delay, self.update_video)

    def on_closing(self):
        self.cap.release()
        self.destroy()

if __name__ == "__main__":
    app = VisionSlideApp()
    app.mainloop()
