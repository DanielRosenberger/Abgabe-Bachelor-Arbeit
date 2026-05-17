from a_star import AStar
from channel import Channel, BundleOfChannels
from reserver import Reserver
from visualizer import Visualizer
import math

class Router:
    
    
    @staticmethod
    def get_bundle(matrix, connection):

        # The middle_lane cannot come to close to other objects. So this method creates a buffer.
        #print("RIGHT BEFORE BLOCKING")
        #Visualizer.visualize(matrix)
        Reserver.block_illegal_positions(connection)
        print("RIGHT AFTER BLOCKING")
        #Visualizer.visualize2(matrix)

        # Deblock the middle lane next to the slices, where the route starts and ends. 
        Reserver.deblock_connection(connection)
        print("START- und LANDEBAHN FREIGEGEBEN")
        
        start = connection.start
        goal = connection.goal
        start_side = connection.sender_side

        # To make routing easier, only the middle points of the data stream is routed. 
        # The result is the center_channel, representing all other channels of the connection.
        AStar.goal = RouterHelper.shift_goal(connection)
        path_start, successful = AStar.a_star(matrix, start, goal, start_side)

        center_channel = Channel.path_to_channel(connection, path_start)
        
        
        # The area is blocked for the next connection. 
        # The channels of this connection will just overwrite the blocking values. 
        Reserver.add_channel(center_channel)

        # The bundle contains all data channels.
        bundle = BundleOfChannels.channel_to_bundle(connection, center_channel)

        return bundle



class RouterHelper:

    @staticmethod
    def shift_goal(connection):
        
        direction = connection.receiver_side
        delta = math.ceil(connection.path_width/2)
        coordinate = connection.goal

        if direction == 0: 
            return (coordinate[0]-delta, coordinate[1])
        elif direction == 1: 
            return (coordinate[0], coordinate[1]+delta )
        elif direction == 2: 
            return (coordinate[0]+delta, coordinate[1] )
        elif direction == 3: 
            return (coordinate[0], coordinate[1]-delta)
        else: 
            raise ValueError()
        