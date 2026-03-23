from umqtt.simple import MQTTClient
import json

callbacks = {}


class NetworkManager:
    def __init__(self, broker, port, client_id, topic):
        self.client = MQTTClient(client_id, broker, port=port)
        self.topic = topic
        self.msg = None

    def connect(self):
        self.client.connect()
        print("Connected to MQTT Broker")

    def publish(self, message):
        self.client.publish(self.topic, message)
        print(f"Published message: {message}")

    def disconnect(self):
        self.client.disconnect()
        print("Disconnected from MQTT Broker")
        
    def message_callback(self, topic, msg):
        """
        預設的訊息處理函數，分發訊息到註冊的回呼函數。
        """
        topic_str = topic.decode()
        msg_str = msg.decode()
        print(f"收到訊息 - 主題: {topic_str}, 訊息: {msg_str}")
        global received_message
        received_message = msg.decode('utf-8')
#         message.split(received_message, ",")
        self.msg = eval(msg_str)
        
        return msg_str

    def set_callback(self, topic, callback):
        """
        註冊回呼函數到特定主題。
        """
        global callbacks
        callbacks[topic] = callback
        print(callbacks)

