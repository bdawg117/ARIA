#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class ARIATerminal(Node):
    def __init__(self):
        super().__init__('aria_terminal')
        
        # Publisher to send input to ARIA
        self.input_publisher = self.create_publisher(String, '/aria/input', 10)
        
        self.get_logger().info("💬 ARIA Terminal ready! Type messages to send to ARIA.")
        self.get_logger().info("Commands: 'quit', 'exit', or Ctrl+C to stop")

    def send_message(self, text):
        """Send message to ARIA via /aria/input topic"""
        msg = String()
        msg.data = text
        self.input_publisher.publish(msg)
        self.get_logger().info(f"📤 Sent to ARIA: \"{text}\"")

def main():
    rclpy.init()
    terminal = ARIATerminal()
    
    print("🤖 ARIA Terminal Interface")
    print("=" * 40)
    print("Type your messages below to send to ARIA")
    print("Commands: 'quit', 'exit', or Ctrl+C to stop")
    print("=" * 40)
    
    try:
        while rclpy.ok():
            try:
                # Get user input
                user_input = input("You: ").strip()
                
                # Check for exit commands
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("👋 Goodbye!")
                    break
                
                # Send non-empty messages to ARIA
                if user_input:
                    terminal.send_message(user_input)
                
                # Process any pending ROS messages
                rclpy.spin_once(terminal, timeout_sec=0.1)
                
            except EOFError:
                # Handle Ctrl+D
                print("\n👋 Goodbye!")
                break
                
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    finally:
        terminal.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()