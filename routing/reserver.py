
import math
from visualizer import Visualizer
class Reserver: 

    path_width = -1

    rectangles = [] 
    channels = []

    matrix = None 

    @staticmethod
    def init_components(connections): 

        Reserver.rectangles = []

        for connection in connections: 

            Reserver.rectangles += connection.sender_slices
            Reserver.rectangles += connection.receiver_slices
        
        print("Anzahl Reserver.rectangles nach init_components: ", len(Reserver.rectangles))
        
    @staticmethod
    def add_channel(channel): 
        Reserver.channels.append(channel)
        ReserverHelper.buffer_channel(channel, block=True)

    
    @staticmethod
    def block_illegal_positions(connection): 
        
        print("Reserver.path_width: ", Reserver.path_width)
        if connection.path_width == Reserver.path_width: 
            return
        
        elif connection.path_width < Reserver.path_width: 
            Reserver.path_width = connection.path_width
            ReserverHelper.delete_all_buffers()
            ReserverHelper.create_all_buffers()
        
        else: 
            Reserver.path_width = connection.path_width
            ReserverHelper.create_all_buffers()
        print("Reserver.path_width: ", Reserver.path_width)
        


    @staticmethod
    def deblock_connection(connection): 

        delta = math.floor(connection.path_width/2)        

        for position, side in [(connection.start, connection.sender_side), (connection.goal, connection.receiver_side)]: 

            if side == 0: 
                x_range = (position[0] - delta, position[0])
                y_range = (position[1], position[1])
            elif side == 1: 
                x_range = (position[0], position[0])
                y_range = (position[1], position[1] + delta)
            elif side == 2: 
                x_range = (position[0], position[0] + delta)
                y_range = (position[1], position[1])
            elif side == 3: 
                x_range = (position[0], position[0])
                y_range = (position[1] - delta, position[1])
            else: 
                raise ValueError()
            
            for x in range(x_range[0], x_range[1]+1):
                for y in range(y_range[0], y_range[1]+1):

                    Reserver.matrix[y,x] = 0

class ReserverHelper: 

    @staticmethod
    def delete_all_buffers(): 
        for rectangle in Reserver.rectangles: 
            ReserverHelper.delete_buffer_rectangle(rectangle)
        for channel in Reserver.channels: 
            ReserverHelper.buffer_channel(channel, block=False, deblock=True)
    
    @staticmethod
    def create_all_buffers(): 
        for rectangle in Reserver.rectangles: 
            ReserverHelper.create_buffer_rectangle(rectangle)
        for channel in Reserver.channels: 
            ReserverHelper.buffer_channel(channel, block=True)
    

    @staticmethod
    def delete_buffer_rectangle(rectangle): 
        
        delta = math.ceil(Reserver.path_width/2)

        for x in range(rectangle.x_range[0]-delta, rectangle.x_range[1]+1+delta): 
            for y in range(rectangle.y_range[0]-delta, rectangle.y_range[1]+1+delta): 
                if Reserver.matrix[y,x] == -1: 
                    Reserver.matrix[y,x] = 0

    @staticmethod
    def create_buffer_rectangle(rectangle): 
        
        delta = math.ceil(Reserver.path_width/2)

        for x in range(rectangle.x_range[0]-delta, rectangle.x_range[1]+1+delta): 
            for y in range(rectangle.y_range[0]-delta, rectangle.y_range[1]+1+delta): 
                if Reserver.matrix[y,x] == 0: 
                    Reserver.matrix[y,x] = -1

    @staticmethod
    def buffer_channel(channel, block=False, deblock=False): 
        
        if (not block and not deblock) or (block and deblock): 
            raise ValueError()
        
        coordinate = None
        last_coordinate = None 
        last_direction = None 

        for direction, steps in channel.directions: 
            
            if last_direction != None: 
                if (last_direction-1)%4 == direction:  # left turn
                    x_range, y_range = ReserverHelper.get_ranges(last_coordinate, last_direction, left_turn=True)
                    
                    if block:
                        ReserverHelper.block_area(x_range, y_range) 
                    if deblock:
                        ReserverHelper.deblock_area(x_range, y_range)

            for i in range(steps): 
                
                if coordinate == None: 
                    coordinate = channel.start_coordinate
                else: 
                    coordinate = ReserverHelper.shift_by_one(coordinate, direction)

                x_range, y_range = ReserverHelper.get_ranges(coordinate, direction)

                if block:
                        ReserverHelper.block_area(x_range, y_range)
                if deblock:
                        ReserverHelper.deblock_area(x_range, y_range)

            last_coordinate = coordinate
            last_direction = direction    


    # This method returns a line. Only when there is left_turn, it returns a rectangle.
    @staticmethod
    def get_ranges(coordinate, direction, left_turn=False): 
        
        # From center_point we have to go over half the channels in both directions 
        # Additionally we have to block the area that the next middle lane is not supposed to touch. 
        delta = Reserver.path_width-1 

        if direction == 0 or direction == 2: 
            x_range = (coordinate[0], coordinate[0])
            y_range = (coordinate[1]-delta, coordinate[1]+delta)

            if left_turn:
                if direction == 0: 
                    x_range = (coordinate[0]-delta, coordinate[0])
                else: 
                    x_range = (coordinate[0], coordinate[0]+delta)

        elif direction == 1 or direction == 3: 
            x_range = (coordinate[0]-delta, coordinate[0]+delta)
            y_range = (coordinate[1], coordinate[1])

            if left_turn:
                if direction == 1: 
                    y_range = (coordinate[1], coordinate[1]+delta)
                else: 
                    y_range = (coordinate[1]-delta, coordinate[1])
        
        else: 
            raise ValueError()
        
        return x_range, y_range
    

    @staticmethod
    def block_area(x_range, y_range): 
        
        for x in range(x_range[0], x_range[1]+1):
            for y in range(y_range[0], y_range[1]+1):
                
                # Only block where there is no object. 
                if Reserver.matrix[y,x] == 0:
                    Reserver.matrix[y, x] = -1


    @staticmethod
    def deblock_area(x_range, y_range): 
        
        for x in range(x_range[0], x_range[1]+1):
            for y in range(y_range[0], y_range[1]+1):
                
                if Reserver.matrix[y,x] == -1:
                    Reserver.matrix[y, x] = 0


    @staticmethod
    def shift_by_one(coordinate, direction): 

        if direction == 0: 
            return (coordinate[0]-1, coordinate[1])
        elif direction == 1: 
            return (coordinate[0], coordinate[1]+1)
        elif direction == 2: 
            return (coordinate[0]+1, coordinate[1])
        elif direction == 3: 
            return (coordinate[0], coordinate[1]-1)
        else: 
            raise ValueError("wrong direction")