from router import Router 
from reserver import Reserver, ReserverHelper

class Placer: 

    lane_width = -1 # TODO 
    number_of_layers = 1

    @staticmethod
    def place_connections(matrix, connections):
        counter = 0
        bundles = []
        for connection in connections: 
            bundle = Router.get_bundle(matrix, connection)
            bundles.append(bundle)
               
            
            counter+=1
            print(f"Placed {counter} of {len(connections)} connections")
        
        for bundle in bundles: 
            Placer.place_bundle(matrix, bundle) 
        
        
        ReserverHelper.delete_all_buffers()


    @staticmethod
    def place_bundle(matrix, bundle):
        

        values = [2]*len(bundle.bundle)

        for i in range(20*bundle.connection.number_of_slices): 
            values[i%len(bundle.bundle)] += 1

        max_value = max(values)
        Placer.number_of_layers = max(max_value, Placer.number_of_layers)

        #for channel in bundle.bundle: 
            #Placer.place_channel(matrix, channel, 3)
        for i in range(len(bundle.bundle)): 
            Placer.place_channel(matrix, bundle.bundle[i], values[i])

    
    @staticmethod
    def place_channel(matrix, channel, ID):

        coordinate = None
        last_coordinate = None 
        last_direction = None 

        for direction, steps in channel.directions: 
            
            if last_direction != None: 
                if (last_direction-1)%4 == direction:  # left turn
                    x_range, y_range = PlacerHelper.get_ranges(last_coordinate, last_direction, left_turn=True)
                    PlacerHelper.fill_matrix(matrix, x_range, y_range, ID)

            for i in range(steps): 
                
                if coordinate == None: 
                    coordinate = channel.start_coordinate
                else: 
                    coordinate = PlacerHelper.shift_by_one(coordinate, direction)

                x_range, y_range = PlacerHelper.get_ranges(coordinate, direction)

                PlacerHelper.fill_matrix(matrix, x_range, y_range, ID)

            last_coordinate = coordinate
            last_direction = direction    


    
class PlacerHelper: 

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
        

    # This method returns a line. Only when there is left_turn, it returns a rectangle.
    @staticmethod
    def get_ranges(coordinate, direction, left_turn=False): 
        if coordinate == None: 
            return (0,0), (0,0)
        delta = Placer.lane_width-1

        if direction == 0: 
            x_range = (coordinate[0], coordinate[0])
            y_range = (coordinate[1], coordinate[1]+delta)

            if left_turn: 
                x_range = (coordinate[0]-delta, coordinate[0])

        elif direction == 1: 
            x_range = (coordinate[0], coordinate[0]+delta)
            y_range = (coordinate[1], coordinate[1])

            if left_turn: 
                y_range = (coordinate[1], coordinate[1]+delta)

        elif direction == 2: 
            x_range = (coordinate[0], coordinate[0])
            y_range = (coordinate[1]-delta, coordinate[1])

            if left_turn: 
                x_range = (coordinate[0], coordinate[0]+delta)

        elif direction == 3: 
            x_range = (coordinate[0]-delta, coordinate[0])
            y_range = (coordinate[1], coordinate[1])

            if left_turn: 
                y_range = (coordinate[1]-delta, coordinate[1])
        else: 
            raise ValueError()
        
        return x_range, y_range
    

    @staticmethod
    def fill_matrix(matrix, x_range, y_range, ID): 
        
        for x in range(x_range[0], x_range[1]+1):
            for y in range(y_range[0], y_range[1]+1):
                matrix[y, x] = ID


