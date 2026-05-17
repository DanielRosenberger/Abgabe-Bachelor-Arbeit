import numpy as np
from placer import Placer
from visualizer import Visualizer
from json_reader import JsonReader
import time

class Main: 
    
    start_time = time.time()
    print("Read input")
    matrix, connections = JsonReader.read_json()

    print("place connections")
    Placer.place_connections(matrix, connections)

    end_time = time.time()
    print("Verstrichene Zeit: ", end_time-start_time)
    
    print("visualize")
    Visualizer.visualize(matrix, Placer.number_of_layers)
    #isualizer.visualize2(matrix)

