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
    def parse_packet(self, buf: bytes):
        if len(buf) != 5:                                  # 固定5字节
            return "收到的数据不是合法数据包"
        if buf[0] != 0xAA or buf[4] != 0xBB:               # 检查包头包尾
            return "收到的数据不是合法数据包"
        d1, d2, sum_recv = buf[1], buf[2], buf[3]          # 取出数据位和校验位
        if sum_recv != ((d1 + d2) & 0xFF):                 # 校验和
            return "数据包校验错误"
        return f"解析成功｜舵机角度：{d1}，备用d2：{d2}"     # 成功

    def recv_loop(self):
        if self.ser is None or not self.ser.is_open:       # 串口没开就返回
            return
        print("[INFO] 开始等待接收数据包...")
        self.buf = bytearray()                             # 拼帧缓冲
        while True:
            data = self.ser.read(64)                       # 读原始字节，不是文本行
            if not data:                                   # 超时没数据就继续等
                continue
            for b in data:                                 # 逐字节处理，防半包/粘包
                if len(self.buf) == 0 and b != 0xAA:       # 没找到包头，杂字节丢掉
                    continue
                self.buf.append(b)                         # 收一个存一个
                if len(self.buf) == 5:                     # 凑满5字节就解析
                    print(f"收到数据包：{self.parse_packet(bytes(self.buf))}")
                    self.buf.clear()                       # 清空，准备下一帧

    def close(self):
        if self.ser and self.ser.is_open:
            self.ser.close()
            print("[INFO] 串口已关闭")
if __name__ == "__main__":
    com = "COM5"  # 改成你设备管理器真实串口号
    comm = SerialCommunication(port=com, baud_rate=115200)
    if comm.open():
        try:
            comm.recv_loop()
        except KeyboardInterrupt:
            print("\n[INFO] 停止接收")
        finally:
            comm.close()
