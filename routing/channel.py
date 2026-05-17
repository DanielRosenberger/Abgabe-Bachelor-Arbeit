import math


class Channel: 
    
    def __init__(self, connection, start_coordinate, directions):
        
        self.connection = connection 
        self.start_coordinate = start_coordinate
        self.directions = directions

    @staticmethod
    def path_to_channel(connection, path_start): 

        current = path_start
        counter = 0
        direction = path_start.direction

        directions = []

        while True: 

            if current.direction == direction: 
                counter += 1

            else: 
                directions.append((direction, counter))
                counter = 1
                direction = current.direction

            if current.successor==None: 
                directions.append((direction, counter))

            if current.successor == None: 
                break

            current = current.successor
        
        print(directions)
        return Channel(connection, path_start.coordinate, directions)


class BundleOfChannels: 

    def __init__(self, bundle, connection):
        self.bundle = bundle
        self.connection = connection


    @staticmethod
    def channel_to_bundle(connection, center_channel):

        bundle = []
        # TEST, später löschen!
        #start_coordinate = Helper.center_to_left(connection, center_channel.start_coordinate)
        #main_channel = Helper.get_neighbor_channel(connection, center_channel, start_coordinate, other_way_around=True) # 
        #bundle = [center_channel, main_channel]
        #return BundleOfChannels(bundle, connection)

        # We get the first channel, by jumping to the outmost left position.
        start_coordinate = Helper.center_to_left(connection, center_channel.start_coordinate)
        main_channel = Helper.get_neighbor_channel(connection, center_channel, start_coordinate, other_way_around=True)
        

        bundle.append(main_channel)

        # All the other positions are right from the first channel. 
        for i in range(connection.lanes_per_layer-1): 
            offset = (i+1) * (3*connection.lane_width)

            start_coordinate = Helper.shift_to_right(connection, main_channel.start_coordinate, offset)
            
            new_channel = Helper.get_neighbor_channel(connection, main_channel, start_coordinate)

            if new_channel != None: 
                bundle.append(new_channel)
        
        return BundleOfChannels(bundle, connection)


class Helper: 

    # This method specifically aims getting the starting coordinate of the very first data channel. 
    # The a_star works with the channel in the middle, so we have to jump to the left. 
    @staticmethod
    def center_to_left(connection, position): 
  
        side = connection.sender_side
        delta = math.floor(connection.path_width/2)-1
        
        if side == 0:
            left = (position[0], position[1]-delta)
        elif side == 1: 
            left = (position[0]-delta, position[1])
        elif side == 2: 
            left = (position[0], position[1]+delta)
        elif side == 3: 
            left = (position[0]+delta, position[1])
        else: 
            raise ValueError()
        
        return left
    
    # This method aims for getting the starting coordinate of any channel but the leftmost. 
    @staticmethod
    def shift_to_right(connection, position, offset): 
        
        side = connection.sender_side

        if side == 0:
            start_coordinate = (position[0], position[1]+offset)
        elif side == 1: 
            start_coordinate = (position[0]+offset, position[1])
        elif side == 2: 
            start_coordinate = (position[0], position[1]-offset)
        elif side == 3: 
            start_coordinate = (position[0]-offset, position[1])
        else: 
            raise ValueError()

        return start_coordinate
    

    @staticmethod
    def get_neighbor_channel(connection, channel, neighbor_start_coordinate, other_way_around=False):
        
        offset = abs(channel.start_coordinate[0]-neighbor_start_coordinate[0]) + abs(channel.start_coordinate[1]-neighbor_start_coordinate[1])
        directions = channel.directions[:] 

        for i in range(len(directions)-1):
            
            current_dir = directions[i][0]
            next_dir = directions[i+1][0]

            current_steps = directions[i][1]
            next_steps = directions[i+1][1]

            if (current_dir-1)%4 == next_dir:
                add_offset = True
            else: 
                add_offset = False 
            
            if other_way_around: 
                add_offset = not add_offset

            if add_offset: 
                directions[i] = (current_dir, current_steps+offset)
                directions[i+1] = (next_dir, next_steps+offset)
            else: 
                directions[i] = (current_dir, current_steps-offset)
                directions[i+1] = (next_dir, next_steps-offset)

            if directions[i][1] <= 0: 
                print("Fehler bei Channel-Erzeugung: ", directions[i])
                #return None
        print(f"Neighbor_channel mit {offset} offset hat folgende directions")
        print(directions)
        return Channel(connection, neighbor_start_coordinate, directions)



        