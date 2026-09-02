import struct, numpy

def read_byte_file_ina(file_path, value_str:str="value", time_str:str="time"):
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

def read_byte_file_bobina(file_path, value_str:str="value", time_str:str="time"):
    measurements = {time_str: [], value_str: []}
    
    with open(file_path, "rb") as file:
        time = 0
        time_step_us = struct.unpack(">i", file.read(4))[0]
        while True:
            line = file.read(4)
            if line is None or line == b'': break
            value = struct.unpack("<f", line)[0]
            measurements[time_str].append(time)
            measurements[value_str].append(value)
            time += time_step_us

    return {
        time_str:  numpy.array(measurements[time_str]),
        value_str: numpy.array(measurements[value_str]),
    }
