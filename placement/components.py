import math

import numpy as np
import sys
from multiprocessing import shared_memory



class Grid: 
    
    def __init__(self, grid_length, chiplets):
         
        field_size = 200 + 4 * grid_length * grid_length
        self.shm = shared_memory.SharedMemory(create=True, size=field_size)
        self.matrix = np.ndarray((grid_length, grid_length), dtype=np.int32, buffer=self.shm.buf)
        self.shape = (grid_length, grid_length)

        
        #self.matrix = np.zeros((grid_length, grid_length), dtype=np.int32)
        self.grid_length = grid_length
        self.center = (math.ceil(grid_length/2),math.ceil(grid_length/2))
        self.chiplets = chiplets

        self.smallest_extension = sys.maxsize
        for chiplet in self.chiplets: 
            self.smallest_extension = min(self.smallest_extension, min(chiplet.die_x_extension, chiplet.die_y_extension))


class Chiplet: 

    def __init__(self, name, logic_x_extension, logic_y_extension):

        # input data 
        self.name = name
        self.logic_x_extension = logic_x_extension
        self.logic_y_extension = logic_y_extension

        self.original_x_extension = logic_x_extension
        self.original_y_extension = logic_y_extension

        # secondary data
        self.connections = []
        #self.offsets = [0,0,0,0]
        self.max_offset = 0

        self.die_x_extension = 0
        self.die_y_extension = 0

        self.die_area = 0
        self.origin = None

        self.sorting_score = 0
        self.cumulative_bandwidth = 0

        self.slice_information = (Slice.aligned_length, Slice.vertical_length, Slice.slice_pitch)

        #self.start_side = 0
        self.relative_slice_centers = []
        self.set_relative_slice_centers()
        self.absolute_slice_centers = []
        self.sides = [] # corresponds with slice centers


        self.placed = False
        self.rotations = 0
        


    def set_relative_slice_centers(self): 
        
        #capacities = [math.floor(self.logic_y_extension/(Slice.aligned_length+Slice.slice_pitch)), math.floor(self.logic_x_extension/(Slice.aligned_length+Slice.slice_pitch)),math.floor(self.logic_y_extension/(Slice.aligned_length+Slice.slice_pitch)), math.floor(self.logic_x_extension/(Slice.aligned_length+Slice.slice_pitch))]
        capacities = [math.floor((self.logic_y_extension+self.slice_information[2])/(self.slice_information[0]+self.slice_information[2])), math.floor((self.logic_x_extension+self.slice_information[2])/(self.slice_information[0]+self.slice_information[2])),math.floor((self.logic_y_extension+self.slice_information[2])/(self.slice_information[0]+self.slice_information[2])), math.floor((self.logic_x_extension+self.slice_information[2])/(self.slice_information[0]+self.slice_information[2]))]
        #print("capacities: ", capacities)
        self.sides = []

        self.relative_slice_centers = []
        #print("stop, start: ",self.slice_information[0]//2, self.logic_y_extension-self.slice_information[0]//2+1 )
        # Links und Rechts 
        if capacities[0] > 0:
            for y in range(self.slice_information[0]//2, self.logic_y_extension-self.slice_information[0]//2+1, self.slice_information[0]+self.slice_information[2]): 
                new_center1 = (-1, y)
                new_center2 = (self.logic_x_extension, y)
                self.relative_slice_centers.append(new_center1)
                self.sides.append(0)
                self.relative_slice_centers.append(new_center2)
                self.sides.append(2)

        # Oben und unten
        if capacities[1] > 0:
            for x in range(self.slice_information[0]//2, self.logic_x_extension-self.slice_information[0]//2+1, self.slice_information[0]+self.slice_information[2]): 
                
                new_center1 = (x, -1)
                new_center2 = (x, self.logic_y_extension)
                self.relative_slice_centers.append(new_center1)
                self.sides.append(3)
                self.relative_slice_centers.append(new_center2)
                self.sides.append(1)
        
        if len(self.relative_slice_centers) < len(self.connections): 
            raise ValueError()
        
        #print("capacity: ", sum(capacities))
        #print("Anzahl slice_center: ", len(self.relative_slice_centers))


    @staticmethod
    def get_sides(capacities): 
        # shows, what side a slice_center is on.
        
        res = []
        for i in range(capacities[0]): 
            res.append(0)
        for i in range(capacities[1]): 
            res.append(1)
        for i in range(capacities[2]): 
            res.append(2)
        for i in range(capacities[3]):
            res.append(3)
        return res
    
    def set_absolute_slice_centers(self):

        #print(f"{self.name} hat {len(self.relative_slice_centers)} relative Slice-Center") 

        self.absolute_slice_centers = [] # resetten, da die Methode wiederholt aufgerufen wird

        for rel_center in self.relative_slice_centers: 
            logic_origin = (self.origin[0]+self.max_offset, self.origin[1]+self.max_offset)
            #print(f"logic origin of {self.name}")
            new_center = (rel_center[0]+logic_origin[0], rel_center[1] + logic_origin[1])
            
            self.absolute_slice_centers.append(new_center)
        
        


    def rotate(self): 
        tmp = self.logic_x_extension
        self.logic_x_extension = self.logic_y_extension
        self.logic_y_extension = tmp 

        tmp = self.die_x_extension
        self.die_x_extension = self.die_y_extension
        self.die_y_extension = tmp 

        self.set_relative_slice_centers()
        

    def set_cumulative_bandwidth(self): 
        for connection in self.connections: 
            self.cumulative_bandwidth += connection.bandwidth


class Connection: 
    
    name_to_object_dict = None 
    
    def __init__(self, sender, receiver, bandwidth):
        
        if Connection.name_to_object_dict == None: 
            raise ValueError("Connection.names nicht initialisiert")

        if sender == receiver: 
            raise ValueError("Sender und Receiver dürfen nicht gleich sein.")
        # input data
        self.sender = Connection.name_to_object_dict[sender]
        self.receiver = Connection.name_to_object_dict[receiver]
        self.bandwidth = bandwidth

        # secondary data
        self.number_of_slices = math.ceil(self.bandwidth/512)
        self.sender_slices = [] 
        self.receiver_slices = []
        self.manhattan_distance = 0
        self.sender_slice_center = None 
        self.receiver_slice_center = None 

        # data especially for routing 
        self.bump_pair_lists = []

        self.score = 0


class Slice: 

    vertical_length = 200
    aligned_length = 500
    original_vertical = -1 
    original_aligned = -1
    slice_pitch = 1
    vertical_rest = 0
    aligned_rest = 0

    def __init__(self, x_range, y_range, side=None):
        self.x_range = x_range
        self.y_range = y_range

        self.side = side # NEU


    @staticmethod 
    def create_slices(chiplet, connection, center): 
        slices = [] 

        # logic_corners
        bottom_left = (chiplet.origin[0] + chiplet.max_offset, chiplet.origin[1] + chiplet.max_offset)
        bottom_right = (chiplet.origin[0] + chiplet.max_offset + (chiplet.logic_x_extension-1), chiplet.origin[1] + chiplet.max_offset)
        top_left = (chiplet.origin[0] + chiplet.max_offset, chiplet.origin[1] + chiplet.max_offset + (chiplet.logic_y_extension-1))
        top_right = (chiplet.origin[0] + chiplet.max_offset + (chiplet.logic_x_extension-1), chiplet.origin[1] + chiplet.max_offset + (chiplet.logic_y_extension-1))
        
        print(chiplet.name)
        print("Bottom-Left: ", bottom_left)
        print("Bottom-Right: ", bottom_right)
        print("Top_Left: ", top_left)
        print("Center", center)
        print("")
        # Seite ableiten
        side = -1
        corner = None


        if center[0] <= bottom_left[0]: 
            side = 0 # links
            corner = (center[0], center[1] - (Slice.aligned_length//2-1))
        elif center[0] >= bottom_right[0]: 
            side = 2 # rechts 
            corner = (center[0], center[1] - (Slice.aligned_length//2-1))
        elif center[1] >= top_left[1]: 
            side = 1 # oben
            corner = (center[0] - (Slice.aligned_length//2-1), center[1] )
        elif center[1] <= bottom_left[1]: 
            side = 3 # unten
            corner = (center[0] - (Slice.aligned_length//2-1), center[1])
        else: 
            print("ACHTUNG: Center lässt sich keiner Seite zuordnen.")
            corner = center # for testing


        for i in range(connection.number_of_slices): 
            offset_from_edge = i * (Slice.vertical_length+chiplet.slice_information[2])
            
            if side == 0: 
                x2 = corner[0] - offset_from_edge
                x1 = x2 - (Slice.vertical_length - 1)
                
                y1 = corner[1]
                y2 = y1 + (Slice.aligned_length-1)

            elif side == 1: 
                x1 = corner[0]
                x2 = x1 + (Slice.aligned_length-1)

                y1 = corner[1] + offset_from_edge
                y2 = y1 + (Slice.vertical_length-1)

            elif side == 2: 
                x1 = corner[0] + offset_from_edge
                x2 = x1 + (Slice.vertical_length-1)

                y1 = corner[1]
                y2 = y1 + (Slice.aligned_length-1)
            elif side == 3: 
                x1 = corner[0]
                x2 = x1 + (Slice.aligned_length-1)

                y2 = corner[1] - offset_from_edge 
                y1 = y2 - (Slice.vertical_length - 1)
            else: 
                raise ValueError()

        
            slices.append(Slice((x1,x2), (y1,y2), side))
        return slices

