import os
import struct
from multiprocessing import Process, Queue, Event

from collections import deque

import time
from datetime import date

class StateWriter:
    def __init__(self,
                 serial,
                 structure,
                 measurement_header,
                 measurement_formater,
                 overwrite,
                 max_measurements=100000000
        ):
        self.serial = serial
        self.queue = Queue()
        self.queue_should_read = Event()
        self.queue_shutdown = Event()
        self.queue_process = Process(target=self.read_to_queue)
        self.datas = deque()

        self.structure = structure

        self.date = date.today()
        print(">>> Current date:", self.date)

        if overwrite:
            self.path_folder = "measurements/" + f"{str(self.date)}"
        else:
            i = 0
            while True:
                self.path_folder = "measurements/" + f"{str(self.date)}_{i:03d}"
                try:
                    os.makedirs(self.path_folder)
                    break
                except OSError:
                    i += 1

        self.index = [0] * len(structure)
        self.index[-1] = -1
        self.measurement_header = measurement_header
        self.measurement_formater = measurement_formater
        self.cur_path = None
        self.cur_file = None
        self.can_write = True

        self.swap_string = b'swp'
        self.error_string = b'er'
        self.overflows = 0

        self.last_measurement_time = None
        self.total_measurements = 0
        self.time_first = None
        self.time_last = None

        self.max_measurements = max_measurements

    def __del__(self):
        if self.cur_file is not None: self.cur_file.close()
        self.queue_shutdown.set()

    def next_model_setup(self, print_end=""):
        time_delta = None
        try:    time_delta = (self.time_last - self.time_first) / 1000000
        except: print(f"(NULL)", end=print_end)
        if time_delta is not None:
            try:    print(f"({((self.total_measurements - 1)/time_delta):.2f}/s)", end=print_end)
            except: print(f"(INF)", end=print_end)

        self.overflows = 0
        self.last_measurement_time = None
        self.total_measurements = 0
        self.time_first = None
        self.time_last = None
    
    def next_file(self) -> bool:
        if self.cur_file is not None: self.cur_file.close()
        i = 1
        while True:
            self.index[-i] += 1
            if (self.index[-i] >= len(self.structure[-i][1])):
                self.index[-i] = 0
                i += 1
                if i > len(self.structure): return False
            else:
                self.cur_path = self.path_folder
                for s, path_mid in enumerate(self.structure[:-1]):
                    self.cur_path += "/" + path_mid[1][self.index[s]]

                if i > 1: self.next_model_setup()
                    
                for g in range(i, 1, -1):
                    j = len(self.structure) - g
                    print(f"\n{"  "*(j)}{self.structure[j][1][self.index[j]]}", end="")
                    if   g == 2: print(":", end=" ")
                    
                os.makedirs(self.cur_path, exist_ok=True)

                self.cur_path += "/" + self.structure[-1][1][self.index[-1]]
                self.cur_file = open(self.cur_path, "wb")
                return True

    def write(self, string:str):
        if not self.can_write: return
        if self.cur_file is None: raise FileNotFoundError
        self.cur_file.write(string)

    def read_to_queue(self):
        print("\t Process -> read_to_queue : started")

        self.queue_should_read.wait()
        print("\t Process -> read_to_queue : reading")

        while not self.queue_shutdown.is_set():
            waiting = int(self.serial.in_waiting / 4)
            if waiting > 0:
                byte_string = self.serial.read(waiting*4)
                list_string = []
                for i in range(waiting):
                    list_string.append(byte_string[i*4:(i+1)*4])
                self.queue.put(list_string)
            time.sleep(0.01)

        print("\t Process -> read_to_queue : ended")

    def read_setup(self):
        measurements_num = 1
        for struct in self.structure[:-1]:
            measurements_num *= len(struct[1])
        states_num = len(self.structure[-1][1])
        self.serial.write(f"{measurements_num}\n{states_num}\n".encode())
        
        self.queue_process.start()
        line = ""    
        while line != "setup_finished":
            try:
                if line != "": print(line)
                line = self.serial.readline().decode().rstrip()

            except KeyboardInterrupt:
                print("Exiting...")
                exit()

            except:
                continue
        self.queue_should_read.set()
        print("Pronto para realizar leituras")
    
    def read_measurement(self):
        measurement_count = 0
        break_aux = False
        while not break_aux:
            self.datas.extend(self.queue.get())
            while len(self.datas):
                data = self.datas.popleft()
                if self.swap_string in data:
                    break_aux = True
                    break
                #if self.error_string in data: error_handling(data)
                try:
                    data = struct.unpack('HH', data) # H: unsigned short
                except KeyboardInterrupt:
                    print("Exiting...")
                    exit()

                except Exception as error:
                    print("Ignored input:", error.args[0])
                
                if (
                    self.last_measurement_time is not None and
                    self.last_measurement_time > data[0]
                ):
                    self.overflows += 1
                
                overflow_ms = self.overflows * (2**16)
                self.last_measurement_time = data[0]
                new_time = data[0] + overflow_ms
                line_to_write = struct.pack("<if", int(new_time), self.measurement_formater(data[1]))
                measurement_count += 1
                
                self.write(line_to_write)
                if self.time_first is None: self.time_first = new_time
                self.time_last = new_time

                if measurement_count >= self.max_measurements and self.can_write:
                    print("Max measurement exceeded")
                    self.can_write = False

        print(f"{measurement_count:6d} | ", end="", flush=True)
        self.total_measurements += measurement_count


    def read_swap(self):
        while True:
            self.datas.extend(self.queue.get())
            while len(self.datas):
                data = self.datas.popleft()
                if self.swap_string in data: return
    
    
    def read_measurements(self):
        for i, s in enumerate(self.structure[:-1]):
            print(f"\n{"  "*i}{s[1][0]}", end="")
        print(":", end=" ", flush=True)

        while self.next_file():
            # waiting for start of measurements
            if (self.index[-1] == 0): self.read_swap()

            self.can_write = True
            self.read_measurement()

        self.next_model_setup("\n")
        
def error_handling(error_bytes:bytes):
    print(f"\n\nAn error ocurred in the esp32: {str(error_bytes)}", end=" ")
    if b'0' in error_bytes: print("Two state swaps ocurred at the same time")
    raise RuntimeError
