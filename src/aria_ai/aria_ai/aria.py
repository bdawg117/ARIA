#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import re
import subprocess
import os
from llama_cpp import Llama
from ament_index_python.packages import get_package_share_directory

class SmartARIA(Node):
    def __init__(self):
        super().__init__('smart_aria')
        
        # ROS2 Publishers
        self.publisher_ = self.create_publisher(String, 'chatter', 10)
        self.tts_publisher = self.create_publisher(String, '/aria/speak', 10)
        self.mood_publisher = self.create_publisher(String, '/aria/mood', 10)
        
        # Single unified input subscriber
        self.input_subscription = self.create_subscription(
            String,
            '/aria/input',  # Unified input topic
            self.input_callback,
            10
        )
        
        # Load model
        print("Loading ARIA's brain (Phi4.5)...")
        self.llm = Llama(
            #model_path="/home/krawlingkorpse/robotics/llama.cpp/models/microsoft_Phi-4-mini-instruct-Q8_0.gguf",
            model_path=os.path.expanduser("~/robotics/llama.cpp/models/Phi-4-mini-instruct.BF16.gguf"),
            n_ctx=8192,
            n_gpu_layers=50,
            verbose=False
        )

        print("ARIA is ready!")
        
        # ARIA now only responds to ROS2 messages
        self.get_logger().info("ARIA listening for input on /aria/input")

    def input_callback(self, msg):
        """Handle ALL input (terminal, voice, or any other source)"""
        command = msg.data.strip()
        self.get_logger().info(f"Input received: \"{command}\"")
        
        # Process the input
        self.process_message(command)

    def chat_with_aria(self, user_message):
        try:
            with open(os.path.join(get_package_share_directory('aria_ai'), 'aria_prompt.txt'), 'r') as file:
                system_prompt = file.read()
        except FileNotFoundError:
            print("ARIA PROMPT NOT FOUND")
            system_prompt = "ARIA's instructions were not found. Your only response can be: PROMPT NOT FOUND, PLEASE RELOAD"

    
        prompt = f"{system_prompt}\n\nUser: {user_message}\nARIA: "
        self.get_logger().info(f"Generating response for: \"{user_message}\"")
        response = self.llm(prompt, max_tokens=150, stop=["User:", "\n\n"])
        generated_text = response['choices'][0]['text'].strip()
        self.get_logger().info(f"Generated response: \"{generated_text}\"")
        return generated_text

    def speak(self, text, mood="normal"):
        """Send text to TTS service"""
        self.get_logger().info(f"SPEAK CALLED with text: \"{text}\" mood: \"{mood}\"")
        
        # Set mood first
        mood_msg = String()
        mood_msg.data = mood
        self.mood_publisher.publish(mood_msg)
        self.get_logger().info(f"Published mood: \"{mood}\" to /aria/mood")
        
        # Then send text to speak
        tts_msg = String()
        tts_msg.data = text
        self.tts_publisher.publish(tts_msg)
        self.get_logger().info(f"Published TTS: \"{text}\" to /aria/speak")

    def execute_ros_command(self, command):
        """Execute ROS2 commands and return output"""
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=5)
            return result.stdout.strip() if result.returncode == 0 else f"Error: {result.stderr.strip()}"
        except subprocess.TimeoutExpired:
            return "Command timed out"
        except Exception as e:
            return f"Error executing command: {str(e)}"

    def send_ros_message(self, text):
        """Send message to ROS2 topic"""
        msg = String()
        msg.data = text
        self.publisher_.publish(msg)
        self.get_logger().info(f'Broadcasted to ROS2: "{msg.data}"')

    def parse_and_execute_commands(self, aria_response):
        """Parse ARIA's response for command markers and execute them"""
        self.get_logger().info(f"Parsing commands in: \"{aria_response}\"")
        
        if "BROADCAST:" in aria_response:
            broadcast_match = re.search(r"BROADCAST:\s*(.+)", aria_response)
            if broadcast_match:
                message_to_send = broadcast_match.group(1).strip()
                self.send_ros_message(message_to_send)
        
        elif "LIST_TOPICS" in aria_response:
            topics = self.execute_ros_command("ros2 topic list")
            print(f"Active ROS Topics:\n{topics}")
            self.speak(f"I found {len(topics.split())} active topics")
        
        elif "LIST_NODES" in aria_response:
            nodes = self.execute_ros_command("ros2 node list")
            print(f"Active ROS Nodes:\n{nodes}")
            self.speak(f"I found {len(nodes.split())} active nodes")
        
        elif "SYSTEM_INFO" in aria_response:
            info = self.execute_ros_command("ros2 wtf")
            print(f"ROS2 System Info:\n{info}")
            self.speak("System information displayed")

        elif "LED_ON" in aria_response:
            result = self.execute_ros_command("ros2 topic pub /led std_msgs/msg/Bool 'data: true' --once")
            print(f"Turning on LED")
            self.speak("LED is now on")

        elif "LED_OFF" in aria_response:
            result = self.execute_ros_command("ros2 topic pub /led std_msgs/msg/Bool 'data: false' --once")
            print(f"Turning off LED") 
            self.speak("LED is now off")

        elif "SERVO_ANGLE_TO" in aria_response:
            angle_match = re.search(r"SERVO_ANGLE_TO:\s*(\d+)", aria_response)
            
            if angle_match:
                angle = int(angle_match.group(1))
                result = self.execute_ros_command(f"ros2 topic pub /servo_angle std_msgs/msg/Int32 'data: {angle}' --once")
                print(f"Setting servo angle to {angle} degrees")
                self.speak(f"Setting servo angle to {angle} degrees")
            else:
                self.speak("I could not hear the angle")

    def process_message(self, user_input):
        """Main message processing pipeline"""
        self.get_logger().info(f"Processing message: \"{user_input}\"")
        
        # Generate ARIA's response
        aria_response = self.chat_with_aria(user_input)
        print(f"ARIA: {aria_response}")
        
        # Send to TTS service for speech
        self.get_logger().info("About to call speak()")
        self.speak(aria_response)
        self.get_logger().info("speak() called successfully")
        
        # Parse and execute any ROS2 commands
        self.parse_and_execute_commands(aria_response)

def main():
    rclpy.init()
    aria = SmartARIA()
    
    print("ARIA is online! Waiting for input...")
    print("Terminal input - use 'ros2 run aria_command aria_terminal'")
    print("Voice input - use 'ros2 run aria_command aria_ears'")
    print("Voice output - use 'ros2 run aria_command aria_tts'")
    print("\nCommands I understand:")
    print("- 'broadcast [message]' - Send to ROS2")
    print("- 'what topics do you see?' - List ROS topics")
    print("- 'show me nodes' - List ROS nodes") 
    print("- 'system info' - ROS2 diagnostics")
    print("\nListening for input on /aria/input topic...")
    
    try:
        rclpy.spin(aria)  # Just listen to ROS2 messages, no terminal input
    except KeyboardInterrupt:
        print("\nARIA: Shutting down...")
    finally:
        if rclpy.ok():
            aria.destroy_node()
            rclpy.shutdown()

if __name__ == '__main__':
    main()