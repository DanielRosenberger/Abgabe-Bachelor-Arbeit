import sys
import os
from multiprocessing import shared_memory
from concurrent.futures import ProcessPoolExecutor
import numpy as np 
from placement.bump import Bump
import math

class PositionFinder: 


    @staticmethod
    def set_position(grid, chiplet): 
        

        # NAME OF THE MEMORY, TO ALLOW SHARED ACCESS. 
        name = grid.shm.name
        number_of_processes = min(8, os.cpu_count())

        arguments = []


        # SMALLEST EXTENSION IS FOR EFFICIENCY
        for i in range(number_of_processes): 
            new_arg =  (chiplet, name, i, number_of_processes, grid.shape, grid.smallest_extension, grid.center) # , Bump.bump_width# Chiplet is copied automatically. So there should be no race conditions. 
            arguments.append(new_arg)

        # Processes are executed. Arguments only differ in index i. 
        # i == start_index for grid-search.
        with ProcessPoolExecutor(max_workers=number_of_processes) as exe:
            results = exe.map(Helper.find_position_parallel, arguments)

        # Each process returns a best position. 
        # Choose the best of the best. 
        best_position, rotations = Helper.choose_best_result(results)
        chiplet.rotations = rotations

        for i in range(rotations): 
            chiplet.rotate()

        chiplet.origin = best_position
        chiplet.start_side = rotations # POSSIBLY CAUSES FAILURE.
        chiplet.set_absolute_slice_centers()

        Helper.set_slices(chiplet)

        

class Helper: 


    @staticmethod
    def set_slices(chiplet): 
    
        conn_partner = None
    
        for connection in chiplet.connections: 
            if connection.sender_slice_center != -1: 
                continue
            conn_partner = Helper.get_conn_partner(chiplet.name, connection)
            
            if not conn_partner.placed: 
                continue

            self_slice_center, other_slice_center =  Helper.find_closest_slice_centers(chiplet, conn_partner, connection)
            #print("set_slices - slice_center: ", self_slice_center, other_slice_center)

            if connection.sender.name == chiplet.name: 
                connection.sender_slice_center = self_slice_center
                connection.receiver_slice_center = other_slice_center
            elif connection.receiver.name == chiplet.name:
                connection.receiver_slice_center = self_slice_center
                connection.sender_slice_center = other_slice_center
            else: 
                raise ValueError()

            #print(f"Slice-Center für {chiplet.name} und {conn_partner.name} gesetzt.")


    @staticmethod
    def find_closest_slice_centers(chiplet, conn_partner, connection): 
        #print(f"{chiplet.name} - Anzahl absoluter Slice-centers: {len(chiplet.absolute_slice_centers)}" )
        #print(f"{chiplet.name} - Länge von sides: {chiplet.sides}")
        #print("")
        #print(f"{conn_partner.name} - Anzahl absoluter Slice-centers: {len(conn_partner.absolute_slice_centers)}" )
        #print(f"{conn_partner.name} - Länge von sides: {conn_partner.sides}")
        # In contrast to get_costs(), here the data structures are changed permanently. 

        min_distance = sys.maxsize
        indices = (-1,-1)
        self_index = 0
        partner_index = 0


        jump_to_center = connection.number_of_slices * chiplet.slice_information[1]
        jump_to_center += (connection.number_of_slices-1)*chiplet.slice_information[2]
        jump_to_center = math.floor( jump_to_center / 2 )
        

        for abs_pos1 in chiplet.absolute_slice_centers:
            
            self_side = chiplet.sides[self_index]

            if self_side == 0: # left
                slice_center1 = (abs_pos1[0] -jump_to_center, abs_pos1[1]) 
            elif self_side == 1: #top 
                slice_center1 = (abs_pos1[0], abs_pos1[1] + jump_to_center)
            elif self_side == 2: #right 
                slice_center1 = (abs_pos1[0] + jump_to_center, abs_pos1[1]) 
            elif self_side == 3: # bottom
                slice_center1 = (abs_pos1[0], abs_pos1[1] - jump_to_center)
            else: 
                raise ValueError("Falsche Seite")
            
            partner_index = 0
            for abs_pos2 in conn_partner.absolute_slice_centers: 
                
                # Anfang 
                partner_side = conn_partner.sides[partner_index]
                if partner_side == 0: # left
                    slice_center2 = (abs_pos2[0] -jump_to_center, abs_pos2[1]) 
                elif partner_side == 1: #top 
                    slice_center2 = (abs_pos2[0], abs_pos2[1] + jump_to_center)
                elif partner_side == 2: #right 
                    slice_center2 = (abs_pos2[0] + jump_to_center, abs_pos2[1]) 
                elif partner_side == 3: # bottom
                    slice_center2 = (abs_pos2[0], abs_pos2[1] - jump_to_center)
                else: 
                    raise ValueError("Falsche Seite")
                #Ende
                
                distance = Helper.manhattan_distance(slice_center1, slice_center2)
                #print(f"Slice_centers {abs_pos1} mit seite {self_side} und {abs_pos2} mit Seite {partner_side} haben Distanz: {distance}")
                #print("Zugehörige verschobene Koordinaten: ", slice_center1, slice_center2)
                #print("")
                if distance < min_distance: 
                    min_distance = distance 
                    indices = (self_index, partner_index)

                partner_index += 1
            self_index += 1
            
        self_slice_center = chiplet.absolute_slice_centers.pop(indices[0])
        other_slice_center = conn_partner.absolute_slice_centers.pop(indices[1])
        chiplet.sides.pop(indices[0])
        conn_partner.sides.pop(indices[1])

        if self_slice_center == None or other_slice_center == None: 
            raise ValueError()

        #print(f"Slice-Center für {chiplet.name} und {conn_partner.name} gefunden.")
        return self_slice_center, other_slice_center
         

    @staticmethod
    def get_conn_partner(own_name, connection): 
        conn_partner = None
        if connection.sender.name == own_name: 
            conn_partner = connection.receiver
        elif connection.receiver.name == own_name:
            conn_partner = connection.sender
        else: 
            raise ValueError()
        
        return conn_partner

    @staticmethod
    def choose_best_result(results): 
        
        min_costs = sys.maxsize
        best_position = None
        rotations = -1

        for result in results: 
            if result[1] < min_costs: 

                best_position = result[0]
                min_costs = result[1]
                rotations = result[2]

        return best_position, rotations

    @staticmethod
    def find_position_parallel(arguments): 

        chiplet = arguments[0]
        name = arguments[1]
        index = arguments[2]
        number_of_processes = arguments[3]
        shape = arguments[4]
        smallest_extension = arguments[5]
        center = arguments[6]
        #bump_width = arguments[7]
        

        # CONNECT WITH SHARED MEMORY
        shm = shared_memory.SharedMemory(name)
        matrix = np.ndarray(shape, dtype=np.int32, buffer=shm.buf)

        position = None 
        costs = sys.maxsize
        rotations = 0


        for i in range(2): # Go through all rotations and return to the original orientation.

            # DECISIONS FOR EFFICIENCY: 
            # stepsize: bump_width > 1   -   The costs don't vary that much between one position and its immediate neighbors. 
            # substraction chiplet.die_x_extension   -   Skip the positions and the edge-area, where the chiplet doesn't fit.
            for x in range(index,shape[0]-chiplet.die_x_extension+1, number_of_processes): #*bump_width 
                for y in range(0, shape[0]-chiplet.die_y_extension+1): # , bump_width 
                    
                    if not Helper.position_is_legal(matrix,smallest_extension, chiplet, x,y): 
                        continue

                    current_costs = Helper.get_costs(chiplet, (x,y))
                    if current_costs < costs or current_costs == costs and Helper.more_central_par(center, (x,y), position):
                        costs = current_costs
                        position = (x,y)
                        rotations = i
            chiplet.rotate()
        
        if position == None: 
            raise ValueError("Keine Position gefunden für ", chiplet.name)

        shm.close()

        return position, costs, rotations


    @staticmethod
    def more_central_par(center, pos1, pos2): 
        # compares manhattan distances to center
        return abs(center[0]-pos1[0]) + abs(center[1]-pos1[1]) < abs(center[0]-pos2[0]) + abs(center[1]-pos2[1])
    

    @staticmethod
    def position_is_legal(matrix, smallest_extension, chiplet, x, y): 

        # CHECK CORNERS FIRST -> more efficient, when there are obstacles.
        bottom_left = (x,y)
        bottom_right = (x+chiplet.die_x_extension-1, y)
        top_left = (x, y+chiplet.die_y_extension-1)
        top_right = (x+chiplet.die_x_extension-1, y+chiplet.die_y_extension-1)

        # if the corners are on the grid, the rest is, too. 
        if Helper.is_out_of_bounds_par(matrix, bottom_left) or Helper.is_out_of_bounds_par(matrix, bottom_right) or Helper.is_out_of_bounds_par(matrix, top_left) or Helper.is_out_of_bounds_par(matrix, top_right): 
            return False
        
        if Helper.neighbors_chiplet_par(matrix, bottom_left) or Helper.neighbors_chiplet_par(matrix, bottom_right) or Helper.neighbors_chiplet_par(matrix, top_left) or Helper.neighbors_chiplet_par(matrix, top_right): 
            return False

        # CHECK EDGES NEXT 
        for dx in range(x, x+chiplet.die_x_extension, max(1,smallest_extension//2)): 
            
            # lower and upper edge
            if Helper.check_lower_edge_par(matrix, (dx,y)) or Helper.check_upper_edge_par(matrix, (dx, y+chiplet.die_y_extension-1)): 
                return False 

        for dy in range(y, y+chiplet.die_y_extension, max(1,smallest_extension//2)): 
            
            # left and right edge
            if Helper.check_left_edge_par(matrix, (x, dy)) or Helper.check_right_edge_par(matrix, (x+chiplet.die_x_extension, dy)): 
                return False 

        # When still no obstacle was found, the space is evenly checked. 
        for dx in range(x, x+chiplet.die_x_extension, max(1,smallest_extension//2)): # 
            for dy in range(y, y+chiplet.die_y_extension, max(1,smallest_extension//2)): # 

                if matrix[dy,dx] != 0: 
                    return False

        return True 
    

    @staticmethod
    def is_out_of_bounds_par(matrix, position): 
        # this method assumes that input cannot be negative -> more efficient. 
        return position[0] >= len(matrix) or position[1] >= len(matrix)


    @staticmethod
    def check_upper_edge_par(matrix, point): 
        point2 = (point[0], point[1]+1)
        
        #if Helper.point_is_legal(grid, point) and grid.matrix[point[1], point[0]] != 0:
         #   return True
        if Helper.point_is_legal_par(matrix, point2) and matrix[point2[1], point2[0]] != 0:
            return True
        
    
    @staticmethod
    def check_lower_edge_par(matrix, point): 
        point2 = (point[0], point[1]-1)
        
        if Helper.point_is_legal_par(matrix, point2) and matrix[point2[1], point2[0]] != 0:
            return True
        
    @staticmethod
    def check_left_edge_par(matrix, point): 
        point2 = (point[0]-1, point[1])
        
        if Helper.point_is_legal_par(matrix, point2) and matrix[point2[1], point2[0]] != 0:
            return True
        
    @staticmethod
    def check_right_edge_par(matrix, point): 
        point2 = (point[0]+1, point[1])
        
       # if Helper.point_is_legal(grid, point) and grid.matrix[point[1], point[0]] != 0:
        #    return True
        if Helper.point_is_legal_par(matrix, point2) and matrix[point2[1], point2[0]] != 0:
            return True

    @staticmethod
    def neighbors_chiplet_par(matrix, point): 
        point1 = point
        point2 = (point[0]-1, point[1])
        point3 = (point[0]+1, point[1])
        point4 = (point[0], point[1]-1)
        point5 = (point[0], point[1]+1)

        if Helper.point_is_legal_par(matrix, point1) and matrix[point1[1], point1[0]] != 0: # point1[0], point1[1]
            return True
        if Helper.point_is_legal_par(matrix, point2) and matrix[point2[1], point2[0]] != 0:
            return True
        if Helper.point_is_legal_par(matrix, point3) and matrix[point3[1], point3[0]] != 0:
            return True
        if Helper.point_is_legal_par(matrix, point4) and matrix[point4[1], point4[0]] != 0:
            return True
        if Helper.point_is_legal_par(matrix, point5) and matrix[point5[1], point5[0]] != 0:
            return True
        return False
    
    @staticmethod
    def point_is_legal_par(matrix, point): 
        if point[0] < 0 or point[1] < 0: 
            return False 
        if point[0] >= len(matrix) or point[1] >= len(matrix): 
            return False 
        return True

    
    @staticmethod
    def point_is_legal(grid, point): 
        if point[0] < 0 or point[1] < 0: 
            return False 
        if point[0] >= grid.grid_length or point[1] >= grid.grid_length: 
            return False 
        return True


    @staticmethod
    def get_costs(chiplet, position): 

        costs = 0

        conn_partner = None
        # data structure shall not be changed permanently -> Copy 
        copy_self_centers = chiplet.relative_slice_centers[:]
        
        for connection in chiplet.connections: 
            if connection.sender.name == chiplet.name: 
                conn_partner = connection.receiver
            elif connection.receiver.name == chiplet.name:
                conn_partner = connection.sender
            else: 
                raise ValueError()
            
            if len(conn_partner.absolute_slice_centers) == 0: 
                continue

            copy_partner_centers = conn_partner.absolute_slice_centers[:]

            min_distance = sys.maxsize
            indices = (0,0)
            index_partner = 0
            index_self = 0

            for abs_pos1 in copy_partner_centers: 
                
                index_self = 0
                for rel_pos in copy_self_centers: 
                    
                    abs_pos2 = (rel_pos[0]+position[0], rel_pos[1]+position[1])

                    distance = Helper.manhattan_distance(abs_pos1, abs_pos2)
                    if distance < min_distance: 
                        min_distance = distance 
                        indices = (index_partner, index_self)
                    
                    index_self += 1
                index_partner += 1
            
            costs += min_distance
            copy_partner_centers.pop(indices[0])
            copy_self_centers.pop(indices[1])

        return costs

    @staticmethod
    def manhattan_distance(pos1, pos2): 
        return abs(pos1[0]-pos2[0]) + abs(pos1[1]-pos2[1])