#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import json
import pyaudio
import vosk
import threading

# ============================================
# ARIA EARS SETTINGS
# ============================================
MODEL_PATH = "/home/krawlingkorpse/robotics/vosk-model-en-us-0.22-lgraph"
SAMPLE_RATE = 16000
CHUNK_SIZE = 8000
WAKE_WORDS = ["aria", "hey aria", "aria please", "area", "orea"]  # Added variations
CONFIDENCE_THRESHOLD = 0.3  # LOWERED from 0.3 to 0.1
# ============================================

class ARIAEars(Node):
    def __init__(self):
        super().__init__('aria_ears')

        # Voice command publisher to /aria/input
        self.voice_publisher = self.create_publisher(String, '/aria/input', 10)

        # Load Vosk model
        self.get_logger().info("🎤 Loading speech model...")
        try:
            self.model = vosk.Model(MODEL_PATH)
            self.rec = vosk.KaldiRecognizer(self.model, SAMPLE_RATE)
            self.rec.SetWords(True)
            self.get_logger().info("✅ Speech model loaded!")
        except Exception as e:
            self.get_logger().error(f"❌ Failed to load speech model: {e}")
            return

        # Setup audio
        try:
            self.p = pyaudio.PyAudio()
            self.stream = self.p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=SAMPLE_RATE,
                input=True,
                frames_per_buffer=CHUNK_SIZE
            )
            self.get_logger().info("✅ Microphone ready!")
        except Exception as e:
            self.get_logger().error(f"❌ Microphone error: {e}")
            return

        self.get_logger().info(f"👂 ARIA Ears listening for: {WAKE_WORDS}")
        self.get_logger().info(f"🔧 Confidence threshold: {CONFIDENCE_THRESHOLD}")

        # Start listening in background thread
        self.listening = True
        self.listen_thread = threading.Thread(target=self.listen_loop)
        self.listen_thread.daemon = True
        self.listen_thread.start()

    def detect_wake_word(self, text):
        """Check if wake word is present and extract command"""
        text_lower = text.lower().strip()
        self.get_logger().info(f"🔍 Checking for wake words in: '{text_lower}'")

        for wake_word in WAKE_WORDS:
            if wake_word in text_lower:
                command = text_lower.replace(wake_word, "").strip()
                self.get_logger().info(f"✅ FOUND wake word '{wake_word}' → command: '{command}'")
                return True, command

        self.get_logger().info("❌ No wake word detected")
        return False, ""

    def listen_loop(self):
        """Main listening loop"""
        self.get_logger().info("🎵 Starting to listen...")

        while self.listening:
            try:
                data = self.stream.read(4000, exception_on_overflow=False)

                # Show partial results (real-time preview)
                partial_result = json.loads(self.rec.PartialResult())
                partial_text = partial_result.get('partial', '')
                if partial_text:
                    print(f"💭 Hearing: {partial_text:<30}", end="\r", flush=True)

                if self.rec.AcceptWaveform(data):
                    # Final recognized phrase
                    result = json.loads(self.rec.Result())
                    text = result.get('text', '').strip()

                    # Calculate average confidence from word-level results
                    words = result.get('result', [])
                    if words:
                        confidence = sum(w.get('conf', 0) for w in words) / len(words)
                    else:
                        confidence = 0.0

                    if text:
                        print()  # Clear partial line
                        self.get_logger().info(f"👂 HEARD: \"{text}\" (avg confidence: {confidence:.2f})")

                        # Process regardless of confidence (Vosk unreliable)
                        self.get_logger().info("✅ Processing text (ignoring confidence score)")

                        # Check for wake word
                        wake_detected, command = self.detect_wake_word(text)

                        if wake_detected:
                            self.get_logger().info("🎯 WAKE WORD DETECTED!")

                            if command:
                                self.get_logger().info(f"🗣️  SENDING COMMAND: \"{command}\"")
                                msg = String()
                                msg.data = command
                                self.voice_publisher.publish(msg)
                                print(f"\n📤 PUBLISHED TO /aria/input: '{command}'\n")
                            else:
                                self.get_logger().info("🤖 ARIA activated but no command - sending 'hello'")
                                msg = String()
                                msg.data = "hello"
                                self.voice_publisher.publish(msg)
                                print(f"\n📤 PUBLISHED TO /aria/input: 'hello'\n")
                        else:
                            self.get_logger().info("💬 Speech detected but no wake word")

                    # Reset recognizer after processing ANY final result
                    self.rec.Reset()

            except Exception as e:
                self.get_logger().error(f"Audio processing error: {e}")
    def destroy_node(self):
        """Clean shutdown"""
        self.get_logger().info("👋 ARIA Ears shutting down...")
        self.listening = False
        if hasattr(self, 'stream'):
            self.stream.stop_stream()
            self.stream.close()
        if hasattr(self, 'p'):
            self.p.terminate()
        super().destroy_node()

def main():
    rclpy.init()
    ears = ARIAEars()

    print("🎤 ARIA Ears Online - Debug Mode!")
    print("=" * 50)
    print("Say: 'Hey ARIA, [command]' or 'ARIA [command]'")
    print("Examples:")
    print("  - 'Hey ARIA, hello'")
    print("  - 'ARIA, broadcast test message'")
    print("  - 'ARIA please, what topics do you see'")
    print()
    print("You'll see:")
    print("💭 Real-time partial speech recognition")
    print("👂 Final recognized text with confidence")
    print("🔍 Wake word detection process")
    print("📤 Messages sent to ARIA")
    print("=" * 50)
    print("Press Ctrl+C to stop")

    try:
        rclpy.spin(ears)
    except KeyboardInterrupt:
        print("\n👋 ARIA Ears shutting down...")
    finally:
        ears.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
