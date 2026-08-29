from python_modules.reader import read_from_esp32

from sys import argv

SERIAL_PORT = '/dev/ttyACM0'
BAUD_RATE = 460800

connection_speed = (
    "banda_larga", "2g", "3g", "4g", "5g"
)

states =  [
    "client__pre_inference",
    "client__send_sample",
    "server__pre_inference",
    "server__inference",
    "server__pos_inference",
    "server__send_result",
    "client__pos_inference"
]

if __name__ == "__main__":
    if len(argv) != 4:
        print("Wrong input")
        print("e.g.: python3 main.py whisper 100 overwrite")
        exit()

    models = None
    if argv[1] == "whisper":
        models = ("tiny", "base", "small", "medium", "large", "turbo")
    elif argv[1] == "yolo":
        models = ("yolov8n", "yolov8s", "yolov8m", "yolov8l", "yolov8x")
    elif argv[1] == "stress":
        structure = (
            ("cores", [f"{x}" for x in range(0, 9)]),
            ("stress", ["test"])
        )
    else:
        print(f"Models {argv[1]} not available")
        exit()

    try:
        inferences_num = int(argv[2])
    except:
        print(f"Could not convert {argv[2]} to integer\n")
        exit()

    if models:
        structure = (
            ("connection",  connection_speed),
            ("models",      models),
            ("inferences",  [f"{x}" for x in range(1, inferences_num + 1)]),
            ("states",      states)
        )

    measurement_header   = "Tension (V)"
    measurement_formater = lambda x: float(x/256 - 1.65)

    if argv[3] == "overwrite":
        overwrite = True
    elif argv[3] == "no_overwrite":
        overwrite = False
    else:
        print("Argument 3 must be overwrite or no_overwrite, got", argv[3])
        exit()

    read_from_esp32(
        SERIAL_PORT, BAUD_RATE,
        structure, measurement_header, measurement_formater,
        overwrite
    )
