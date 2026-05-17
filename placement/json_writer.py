import json
import os 
import math 
from placement.bump import Bump
from placement.components import Slice

class JsonWriter: 
    
    horizontal_width = -1

    @staticmethod
    def write_json(grid, connections): 
        
        with open('placement/input.json', 'r') as file:
            input = json.load(file)
       
        meta_info = {
            "grid_length" : grid.grid_length,
            "layers" : input["meta_info"]["layers"], 
            "horizontal_width" : JsonWriter.horizontal_width, #Slice.aligned_length, 
            "control_distance" : Slice.vertical_length, 
            "lane_width" : math.floor(Bump.bump_width // 2)
            }

        connection_list = Helper.get_connection_list(connections)    


        data = {"meta_info": meta_info, "connections": connection_list}


        # PASST 
        base_path = os.path.dirname(__file__)
        file_path = os.path.join(base_path, "placement_output.json")

        with open(file_path, "w") as f:
            json.dump(data, f, indent=4)



class Helper: 


    @staticmethod
    def get_connection_list(connections): 

        connection_list = []

        for connection in connections: 

            connection_dict = Helper.get_connection_dict(connection)
            connection_list.append(connection_dict)

        return connection_list


    @staticmethod
    def get_connection_dict(connection): 
        
        dict = {} 

        dict["sender_side"] = connection.sender_slices[0].side
        dict["receiver_side"] = connection.receiver_slices[0].side
        dict["number_of_slices"] = connection.number_of_slices

        start, goal = Helper.get_start_and_goal(connection)
        
        dict["start_x"] = start[0]
        dict["start_y"] = start[1]
        
        dict["goal_x"] = goal[0]
        dict["goal_y"] = goal[1]

        dict["sender_slices"] = Helper.process_slices(connection.sender_slices)
        dict["receiver_slices"] = Helper.process_slices(connection.receiver_slices)

        return dict


    @staticmethod
    def process_slices(slices): 

        dict_list = []

        for slice in slices:
            slice_dict = {}

            slice_dict["x_begin"] = slice.x_range[0]
            slice_dict["x_end"] = slice.x_range[1]

            slice_dict["y_begin"] = slice.y_range[0]
            slice_dict["y_end"] = slice.y_range[1]

            dict_list.append(slice_dict)
        
        return dict_list


    @staticmethod
    def get_start_and_goal(connection): 

        # the last is the outermost slice 
        sender_slice = connection.sender_slices[len(connection.sender_slices)-1]
        receiver_slice = connection.receiver_slices[len(connection.receiver_slices)-1]

        sender_avg_x = math.floor(0.5*(sender_slice.x_range[0]+sender_slice.x_range[1]))
        sender_avg_y = math.floor(0.5*(sender_slice.y_range[0]+sender_slice.y_range[1]))
        receiver_avg_x = math.floor(0.5*(receiver_slice.x_range[0]+receiver_slice.x_range[1]))
        receiver_avg_y = math.floor(0.5*(receiver_slice.y_range[0]+receiver_slice.y_range[1]))

        if sender_slice.side == 0: 
            start = (sender_slice.x_range[0]-1, sender_avg_y) 
        elif sender_slice.side == 1: 
            start = (sender_avg_x, sender_slice.y_range[1]+1) 
        elif sender_slice.side == 2: 
            start = (sender_slice.x_range[1]+1, sender_avg_y) 
        elif sender_slice.side == 3: 
            start = (sender_avg_x, sender_slice.y_range[0]-1)
        else: 
            raise ValueError("get_start_and_goal - illegal side")

        if receiver_slice.side == 0: 
            goal = (receiver_slice.x_range[0]-1, receiver_avg_y)
        elif receiver_slice.side == 1: 
            goal = (receiver_avg_x, receiver_slice.y_range[1]+1)
        elif receiver_slice.side == 2: 
            goal = (receiver_slice.x_range[1]+1, receiver_avg_y)
        elif receiver_slice.side == 3: 
            goal = (receiver_avg_x, receiver_slice.y_range[0]-1)
        else: 
            raise ValueError("get_start_and_goal - illegal side")

        return start, goal



class Archive: 

    @staticmethod
    def convert_chiplets_to_dict(chiplets): 

        dict_list = []
        for chiplet in chiplets: 
            dict_list.append(Archive.convert_chiplet_to_dict(chiplet))

        return dict_list
    
    @staticmethod
    def convert_chiplet_to_dict(chiplet):
        dict = {} 

        dict["die_x_begin"] = chiplet.origin[0]
        dict["die_x_end"] = chiplet.origin[0] + chiplet.die_x_extension - 1
        dict["die_y_begin"] = chiplet.origin[1]
        dict["die_y_end"] = chiplet.origin[1] + chiplet.die_y_extension - 1


        dict["logic_x_begin"] = chiplet.origin[0] + chiplet.offsets[0]
        dict["logic_x_end"] = dict["logic_x_begin"] + chiplet.logic_x_extension - 1
        dict["logic_y_begin"] = chiplet.origin[1] + chiplet.offsets[3]
        dict["logic_y_end"] = dict["logic_y_begin"] + chiplet.logic_y_extension - 1

        return dict
    

    @staticmethod
    def convert_connections_to_dict(connections): 

        dict_list = []

        for connection in connections: 
            dict = Archive.convert_connection_to_dict(connection)
            dict_list.append(dict)
        
        return dict_list
    
    @staticmethod
    def convert_connection_to_dict(connection): 
        
        dict = {}

        dict["bandwidth"] = connection.bandwidth
        dict["manhattan_distance"] = connection.manhattan_distance # TODO muss noch deklariert und initialisiert werden.

        dict["slice_pairs"] = []

        for i in range(len(connection.sender_slices)): 

            if len(connection.sender_slices) != len(connection.receiver_slices): 
                print("ACHTUNG: Slices-Anzahlen passen nicht: ", connection.sender, connection.receiver, connection.bandwidth)
                raise ValueError()

            sender = connection.sender_slices[i]
            receiver = connection.receiver_slices[i]

            slice_pair = {}

            slice_pair["sender_x_begin"] = sender.x_range[0]
            slice_pair["sender_x_end"] = sender.x_range[1]

            slice_pair["sender_y_begin"] = sender.y_range[0]
            slice_pair["sender_y_end"] = sender.y_range[1]


            slice_pair["receiver_x_begin"] = receiver.x_range[0]
            slice_pair["receiver_x_end"] = receiver.x_range[1]

            slice_pair["receiver_y_begin"] = receiver.y_range[0]
            slice_pair["receiver_y_end"] = receiver.y_range[1]

            dict["slice_pairs"].append(slice_pair)

        return dict
    


