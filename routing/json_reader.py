
import json
import numpy as np 

import math

from reserver import Reserver
from placer import Placer
from a_star import Path


class JsonReader: 
    
    @staticmethod
    def read_json(): 
        with open('placement/placement_output.json', 'r') as file:
            data = json.load(file)

        grid_length = data["meta_info"]["grid_length"]
        matrix = np.zeros((grid_length, grid_length))
        
        path_width = data["meta_info"]["horizontal_width"]
        lane_width = data["meta_info"]["lane_width"]

        Connection.lane_width = lane_width
        Placer.lane_width = lane_width
        Path.offset = math.ceil(path_width/2)

        matrix, connections = ReaderHelper.init_connections(matrix, data["connections"], path_width)
        Reserver.init_components(connections)
        Reserver.matrix = matrix
        ReaderHelper.insert_slices(matrix, connections)

        return matrix, connections


class ReaderHelper: 

    @staticmethod
    def init_connections(matrix, connections_dict, path_width): 
        
        connections = []

        for connection_dict in connections_dict: 
            print(connection_dict)
            new_connection = Connection.maker(connection_dict, path_width)

            sender_slices = []
            receiver_slices = []

            for slice_dict in connection_dict["sender_slices"]: 
                sender_slices.append(Slice.maker(slice_dict))
            for slice_dict in connection_dict["receiver_slices"]: 
                receiver_slices.append(Slice.maker(slice_dict))
            
            new_connection.sender_slices = sender_slices
            new_connection.receiver_slices = receiver_slices

            connections.append( new_connection )

        return matrix, connections
    

    @staticmethod
    def insert_slices(matrix, connections): 
        
        for connection in connections:

            for slice in connection.sender_slices: 
                
                for x in range(slice.x_range[0], slice.x_range[1]+1):
                    for y in range(slice.y_range[0], slice.y_range[1]+1): 
                        
                        matrix[y,x] = 1

            for slice in connection.receiver_slices: 
                
                for x in range(slice.x_range[0], slice.x_range[1]+1):
                    for y in range(slice.y_range[0], slice.y_range[1]+1): 
                        
                        matrix[y,x] = 2


class Connection: 

    lane_width = -1

    def __init__(self, start, goal, sender_side, receiver_side, number_of_slices, path_width):
        
        self.start = start
        self.goal = goal

        self.distance = abs(self.start[0]-self.goal[0]) + abs(self.start[1]-self.goal[1])

        self.sender_side = sender_side
        self.receiver_side = receiver_side

        self.number_of_slices = number_of_slices
        
        self.path_width = path_width
        self.lanes_per_layer = math.floor(path_width/(3*Connection.lane_width)) # 2*lane_width == lane_pitch

        self.sender_slices = None 
        self.receiver_slices = None

    @staticmethod
    def maker(connection_dict, path_width): 
        
        start = (connection_dict["start_x"], connection_dict["start_y"])
        goal = (connection_dict["goal_x"], connection_dict["goal_y"])

        sender_side = connection_dict["sender_side"]
        receiver_side = connection_dict["receiver_side"]

        number_of_slices = connection_dict["number_of_slices"]

        return Connection(start, goal, sender_side, receiver_side, number_of_slices, path_width)


    def reduce_path_width(self):
        self.path_width = math.floor(0.9 * self.path_width)


class Slice: 

    def __init__(self, x_range, y_range):
        
        self.x_range = x_range
        self.y_range = y_range
    
    @staticmethod
    def maker(slice_dict): 
        x_range = (slice_dict["x_begin"], slice_dict["x_end"])
        y_range = (slice_dict["y_begin"], slice_dict["y_end"])

        return Slice(x_range, y_range)