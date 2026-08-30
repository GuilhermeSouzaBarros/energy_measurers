import struct, numpy

def read_byte_file(file_path, value_str:str="value", time_str:str="time"):
    measurements = {time_str: [], value_str: []}
    with open(file_path, "rb") as file:
        while True:
            line = file.read(8)
            if line is None or line == b'': break
            time, value = struct.unpack("<if", line)
            measurements[time_str].append(time)
            measurements[value_str].append(value)

    return {
        time_str:  numpy.array(measurements[time_str]),
        value_str: numpy.array(measurements[value_str]),
    }
