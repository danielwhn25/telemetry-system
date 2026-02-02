import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import sys, serial, csv, os

print(f"Current Working Directory: {os.getcwd()}")

ser = serial.Serial(
    port='COM3', 
    baudrate=115200, 
    parity=serial.PARITY_NONE, 
    stopbits=serial.STOPBITS_ONE,
    bytesize=serial.EIGHTBITS,
    timeout=1
)

csv_file = open('temp_data.csv', 'w', newline='') 

csv_writer = csv.writer(csv_file)
csv_writer.writerow(['Time (s)', 'Live Temperature (C)', 'Cumulative Average (C)'])

fig = plt.figure()
ax = fig.add_subplot(111)
line, = ax.plot([], [], lw=2, color='blue', label='Live Temp')
line_avg, = ax.plot([], [], lw=2, color='red', linestyle='--', label='Cumulative Avg')

ax.set_ylabel('Temperature (°C)', fontsize=12)
ax.set_xlabel('Time (Samples)', fontsize=12)
ax.legend(loc='upper right')

xsize = 100
ax.set_ylim(0, 100) 
ax.set_xlim(0, xsize)
ax.grid(True)
xdata, ydata, avg_data = [], [], []
cumulative_sum = 0

def data_gen():
    t = -1
    while True:
        t += 1
        line_bytes = ser.readline()
        if line_bytes:
            try:
                val = float(line_bytes.decode('utf-8').strip())
                yield t, val
            except (ValueError, UnicodeDecodeError):
                pass

def run(data):
    global cumulative_sum
    t, y = data
    
    if t > -1:
        xdata.append(t)
        ydata.append(y)
        
        cumulative_sum += y
        current_avg = cumulative_sum / len(xdata)
        avg_data.append(current_avg)
        
        csv_writer.writerow([t, y, f"{current_avg:.2f}"])
        csv_file.flush() 
        
        if t > xsize:
            ax.set_xlim(t - xsize, t)
        
        line.set_data(xdata, ydata)
        line_avg.set_data(xdata, avg_data)
        
        new_title = f'Lab 3 | Live: {y:.1f}°C | Avg: {current_avg:.1f}°C'
        ax.set_title(new_title, fontsize=14, fontweight='bold', color='navy')

    return line, line_avg

def on_close_figure(event):
    csv_file.close()
    if ser.is_open:
        ser.close()
    sys.exit(0)

fig.canvas.mpl_connect('close_event', on_close_figure)

ani = animation.FuncAnimation(
    fig, run, data_gen, blit=False, interval=100, repeat=False, cache_frame_data=False
)

plt.show()