#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import subprocess
import os
import tempfile

class ARIATTSService(Node):
    def __init__(self):
        super().__init__('aria_tts_service')
        
        # TTS Configuration
        self.piper_path = "/home/krawlingkorpse/robotics/aria_cc/piper/piper"
        self.model_path = "/home/krawlingkorpse/robotics/aria_cc/piper/models/en_US-libritts_r-medium.onnx"
        
        # Voice personalities (your saved voices)
        self.voice_moods = {
            "normal": 15,      # Your choice
            "friendly": 89,    # Your choice
            "professional": 42 # Backup
        }
        
        self.current_mood = "normal"
        
        # Subscribe to TTS requests
        self.tts_subscription = self.create_subscription(
            String, '/aria/speak', self.speak_callback, 10)
        
        self.mood_subscription = self.create_subscription(
            String, '/aria/mood', self.mood_callback, 10)
        
        self.get_logger().info("🎤 ARIA TTS Service ready!")
    
    def speak_callback(self, msg):
        """Handle TTS requests"""
        self.speak(msg.data)
    
    def mood_callback(self, msg):
        """Handle mood changes"""
        if msg.data in self.voice_moods:
            self.current_mood = msg.data
            self.get_logger().info(f"🎭 Voice mood: {self.current_mood}")
    
    def clean_text_for_speech(self, text):
        """Clean text for better TTS output"""
        # Remove command markers that shouldn't be spoken
        text = text.replace("BROADCAST:", "")
        text = text.replace("LIST_TOPICS", "")
        text = text.replace("LIST_NODES", "")
        text = text.replace("SYSTEM_INFO", "")
        
        # Clean up formatting
        text = text.replace('"', '')  # Remove quotes
        text = text.replace('\n', ' ')  # Replace newlines with spaces
        text = text.replace('  ', ' ')  # Replace double spaces
        text = text.strip()
        
        # Limit length (TTS works better with shorter chunks)
        if len(text) > 200:
            text = text[:200] + "..."
        
        return text
    
    def speak(self, text):
        """Generate and play speech using file input (safer than echo)"""
        try:
            # Clean the text first
            clean_text = self.clean_text_for_speech(text)
            
            if not clean_text.strip():
                return  # Don't speak empty text
            
            speaker = self.voice_moods[self.current_mood]
            
            # Write text to temporary file (avoids shell quoting issues)
            with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
                f.write(clean_text)
                temp_file = f.name
            
            try:
                # Use file input instead of echo
                cmd = [
                    self.piper_path,
                    '--model', self.model_path,
                    '--speaker', str(speaker),
                    '--output_file', '/tmp/aria_speech.wav'
                ]
                
                with open(temp_file, 'r') as input_file:
                    subprocess.run(cmd, stdin=input_file, check=True, capture_output=True)
                
                # Play the audio (non-blocking)
                os.system("aplay /tmp/aria_speech.wav > /dev/null 2>&1 &")
                self.get_logger().info(f"🗣️ Spoke ({self.current_mood}): {clean_text[:50]}...")
                
            finally:
                # Clean up temp file
                os.unlink(temp_file)
                
        except Exception as e:
            self.get_logger().error(f"TTS failed: {e}")

def main():
    rclpy.init()
    tts_service = ARIATTSService()
    
    try:
        rclpy.spin(tts_service)
    except KeyboardInterrupt:
        pass
    finally:
        tts_service.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()