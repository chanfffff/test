import serial
from serial.tools import list_ports

class SerialCommunication:
    def __init__(self, port: str, baud_rate: int = 115200):
        self.port = port
        self.baud_rate = baud_rate
        self.ser = None

    def open(self) -> bool:
        try:
            self.ser = serial.Serial(
                port=self.port,
                baudrate=self.baud_rate,
                timeout=0.1
            )
            print(f"[INFO] 串口 {self.port} 打开成功，波特率：{self.baud_rate}")
            return True
        except Exception as e:
            print(f"[ERROR] 串口打开失败: {e}")
            return False

    def parse_packet(self, raw_data: bytes):
        buf = bytearray(raw_data)

        if len(buf) == 5 and buf[0] == 0xAA and buf[4] == 0xBB:
            d1 = buf[1]
            d2 = buf[2]
            sum_recv = buf[3]
            sum_calc = (d1 + d2) & 0xFF
            if sum_recv == sum_calc:
                return f"解析成功 | 舵机角度：{d1}，备用d2：{d2}"
            else:
                return "数据包校验错误"
        return "收到的数据不是合法数据包"

    def recv_loop(self):
        if self.ser is None or not self.ser.is_open:
            return
        print("[INFO] 开始等待接收数据包...")
        while True:
            raw = self.ser.read(5)
            if len(raw) == 5:
                packet = self.parse_packet(raw)
                print(f"收到数据包：{packet}")

    def close(self):
        if self.ser and self.ser.is_open:
            self.ser.close()
            print("[INFO] 串口已关闭")

if __name__ == "__main__":

    com = "COM7"
    comm = SerialCommunication(port=com, baud_rate=115200)
    if comm.open():
        try:
            comm.recv_loop()
        except KeyboardInterrupt:
            print("\n[INFO] 停止接收")
        finally:
            comm.close()



