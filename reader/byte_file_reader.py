import struct, numpy

def read_byte_file(file_path):
    measurements = {"time": [], "value": []}
    with open(file_path, "rb") as file:
        while True:
            line = file.read(8)
            if line is None: break
            time, value = struct.unpack("<if", line)
            measurements["time"].append(time)
            measurements["value"].append(value)
    return numpy.array(
        [measurements["time"], measurements["value"]]
    )
