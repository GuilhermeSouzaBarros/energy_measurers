import os
from byte_file_reader import *
import matplotlib.pyplot as pyplot
import pandas
import numpy

pyplot.rcParams['figure.figsize'] = [19.2, 10.8]
pyplot.rcParams['savefig.dpi'] = 100

from pathlib import Path
import os

states = [
    {"file_path": "client__pre_inference", "label": "Cliente: Pré-inferência",      "color": "lightgreen"},
    {"file_path": "client__send_sample",   "label": "Cliente: Envio de amostra",    "color": "green"},
    {"file_path": "server__pre_inference", "label": "Servidor: Pré-inferência",     "color": "lightcoral"},
    {"file_path": "server__inference",     "label": "Servidor: Inferência",         "color": "red"},
    {"file_path": "server__pos_inference", "label": "Servidor: Pós-inferência",     "color": "firebrick"},
    {"file_path": "server__send_result",   "label": "Servidor: Envio de resultado", "color": "darkred"},
    {"file_path": "client__pos_inference", "label": "Cliente: Pós-inferência",      "color": "darkgreen"},
]

def plot_graph(
    path_measurement, states, measurement_str:str,
    measurement_label:str, measurement_unit:str, title:str,
    plot_total_energy:bool=True, show:bool=False, path_save:str|None=None, fig_file_name:str=None
):
    time_str = "time"

    folder_path = Path(path_measurement)
    if not folder_path.is_dir():
        print(str(folder_path), "is not a folder")
        exit()
    print(folder_path)
    fig, ax1 = pyplot.subplots()
    ax2 = ax1.twinx()
    
    file_paths = [s["file_path"] for s in states]
    
    # adjust the start time to 0 and change from ms to seconds
    min_timestamp_raw = None
    datas = []
    for i, path in enumerate(file_paths):
        file_path = folder_path.joinpath(path)
        data = read_byte_file_bobina(file_path, measurement_str, time_str)
        if (data[time_str][2] < data[time_str][0]):
            print(data[time_str][:10], '\n', data[measurement_str][:10])
        if (len(data[time_str]) > 0):
            min_timestamp_cur = min(data[time_str])
            if min_timestamp_raw is None or min_timestamp_raw > min_timestamp_cur:
                min_timestamp_raw = min_timestamp_cur
        datas.append(data)

    datas_att = []
    i = 0
    for data in datas:
        data[time_str] = data[time_str] / 1000000
        if i > 0 and max(datas[i-1][time_str]) > min(data[time_str]):
            data[time_str] -= min(data[time_str])
            data[time_str] += max(datas[i-1][time_str])
            print("Time measurements are not ordered and have been adjusted")
            print("Check if the are no errors in measurement")
            
        datas_att.append(pandas.DataFrame(data))
        i += 1

    datas = datas_att
    for i, data in enumerate(datas):
        if len(data[time_str]) == 0: continue
        ax1.axvspan(
            min(data[time_str]), max(data[time_str]),
            label=states[i]["label"], facecolor=states[i]["color"],
            alpha=0.5
        )

    # plot the power consumed line
    data = pandas.concat(datas, axis=0, ignore_index=True)
    ax1.plot(
        data[time_str], data[measurement_str],
        label=measurement_label, linestyle="solid", linewidth=1, color="green", alpha=1.0
    )
    ax1.scatter(
        data[time_str], data[measurement_str],
        s=3, c="green", alpha=1.0
    )
    

    # plot the horizontal dotted lines
    measurement_mean = numpy.mean(data[measurement_str])
    measurement_min = min(data[measurement_str])
    measurement_max = max(data[measurement_str])

    ax1.axhline(y=measurement_mean, label=f"Média = {measurement_mean:.3f} {measurement_unit}", linestyle="--", color="orange", alpha=1.0)
    ax1.axhline(y=measurement_min,  label=  f"Min = { measurement_min:.3f} {measurement_unit}", linestyle=":",  color="red"   , alpha=1.0)
    ax1.axhline(y=measurement_max,  label=  f"Max = { measurement_max:.3f} {measurement_unit}", linestyle=":",  color="red"   , alpha=1.0)


    # Configure labels and axis of power plot
    ax1.set_xlabel("Tempo (s)")
    ax1.set_ylabel(measurement_str, color="green")
    ax1.tick_params("y", colors="green")
    ax1.grid(True)

    min_timestamp = min(data[time_str])
    max_timestamp = max(data[time_str])
    
    padding = (
        (max_timestamp - min_timestamp) * 0.025,
        (measurement_max - measurement_min) * 0.05,
    )
    
    ax1.axis([
        min_timestamp - padding[0],
        max_timestamp + padding[0],
        measurement_min - padding[1],
        measurement_max + padding[1]
    ]) 

    # calculates the total energy consumed through simple integration
    power = [0]
    i = 1
    measurement_count = len(data[measurement_str])
    while i < measurement_count:
        # calculates the area of the trapezium from one point to the other
        power.append(float(
            power[-1] +
            (data[measurement_str][i] + data[measurement_str][i-1]) * (data[time_str][i] - data[time_str][i-1])
        ))
        i += 1


    # Configure labels and axis of total consumed plot
    if plot_total_energy:
        ax2.plot(
            list(data[time_str]), power,
            label=f"Energia Acumulada ({(power[-1]):.2f} J)", linestyle="solid", linewidth=1.5, color="blue", alpha=1.0
        )
        ax2.set_facecolor("none")
        ax2.set_ylabel(f"Energia Acumulada (J)", color="blue")
        ax2.tick_params("y", colors="blue")
    

    # joins both plots together
    handles1, labels1 = ax1.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    all_handles = handles1 + handles2
    all_labels = labels1 + labels2

    ax1.legend(all_handles, all_labels, loc='upper left', fontsize=10)
    pyplot.title(title)

    pyplot.tight_layout()

    if path_save:
        os.makedirs(path_save, exist_ok=True)
        if path_save[-1] != "/": path_save += "/"
        pyplot.savefig(path_save + fig_file_name + ".png", format="png")
    
    if show:
        print(f"Showing: {title}")
        pyplot.show()
    pyplot.close("all")

if __name__=="__main__":
    # just a massive for loop to find each inference saved in the folder
    # and configure the legends and file name accordingly
    
    PLOT_LIMIT = 2
    path = ["measurements"]
    for m_type in ["server_bobina"]:
        path.append(m_type)
        print("Currently:", m_type)

        for con in os.listdir("/".join(path)):
            path.append(con)

            for model in os.listdir("/".join(path)):
                path.append(model)

                for i, inference in enumerate(os.listdir("/".join(path))):
                    if i >= PLOT_LIMIT: break
                    path.append(str(i+1))
                    model_name = ("whisper_" if "yolo" not in model else "") + model
                    #try:
                    plot_graph(
                            path_measurement="/".join(path),
                            states=states,
                            measurement_str="Tension (V)",
                            measurement_label="Tension (V)",
                            measurement_unit="V",
                            title=f"Medições do modelo: {model_name}",
                            plot_total_energy=True,
                            show=True,
                            path_save=f"graphs/{m_type}/",
                            fig_file_name=f"{model_name}_{i:02d}"
                        )
                    #except ValueError:
                    #    print("empty state, skip")

                    path.pop()
                path.pop()
            path.pop    
        path.pop()
        print("\tFinished", model)
