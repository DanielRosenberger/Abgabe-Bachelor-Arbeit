
from placement.components import Chiplet, Connection, Slice
from placement.minimizer import Minimizer
import math
from placement.bump import Bump
from placement.grid_placer import ChipletPlacer
from placement.json_writer import JsonWriter

class InputReader: 

    @staticmethod
    def read_input(chiplet_dict, connection_dict, meta_info_dict): 
        print("READ INPUT")
        #with open('input.json', 'r') as file:
         #   data = json.load(file)

        InputReaderHelper.set_meta_info(meta_info_dict) # nur für test
        if Slice.aligned_length == -1: 
            raise ValueError("ALIGNED_LENGTH trotz set_meta_info auf -1")
        chiplets = InputReaderHelper.init_chiplets(chiplet_dict)
        connections = InputReaderHelper.init_connections(connection_dict, chiplets)

        InputReaderHelper.map_to_smaller_numbers(chiplets)

        return chiplets, connections



class InputReaderHelper: 

    @staticmethod
    def map_to_smaller_numbers(chiplets): 

        InputReaderHelper.set_biggest_divisor(chiplets)
        

        Slice.original_vertical = Slice.vertical_length
        Slice.original_aligned = Slice.aligned_length
        JsonWriter.horizontal_width = math.floor(0.85*(0.5*(Slice.vertical_length + Slice.aligned_length))) # 0.7 * avg(vertical, aligned)
        # FEHLER: Floor statt ceil 
        Slice.vertical_length = math.ceil( Slice.vertical_length / Minimizer.biggest_divisor )
        Slice.aligned_length = math.ceil( Slice.aligned_length / Minimizer.biggest_divisor )
        Slice.slice_pitch = Bump.bump_width = min(1, math.ceil( Bump.bump_width / Minimizer.biggest_divisor ) )
        
        ChipletPlacer.min_gap = math.ceil(0.5*(Slice.vertical_length + Slice.aligned_length))#math.ceil(1.4 * (JsonWriter.horizontal_width / Minimizer.biggest_divisor) )  #2*Slice.aligned_length # could also be handled as an input.

        print("Slice-Pitch der Miniaturisierung: ", Slice.slice_pitch)

        for chiplet in chiplets: 

            chiplet.logic_x_extension = math.ceil( chiplet.logic_x_extension / Minimizer.biggest_divisor )
            chiplet.logic_y_extension = math.ceil( chiplet.logic_y_extension / Minimizer.biggest_divisor )
        
            chiplet.slice_information =  (Slice.aligned_length, Slice.vertical_length, Slice.slice_pitch)
            chiplet.set_relative_slice_centers()


    @staticmethod
    def set_biggest_divisor(chiplets):

        Minimizer.get_biggest_divisor(Slice.aligned_length)
        Minimizer.get_biggest_divisor(Slice.vertical_length)

        for chiplet in chiplets: 
            Minimizer.get_biggest_divisor(chiplet.logic_x_extension)
            Minimizer.get_biggest_divisor(chiplet.logic_y_extension)
             


    @staticmethod
    def set_meta_info(meta_info_dict): 
        Slice.aligned_length = meta_info_dict["slice_aligned_length"]
        Slice.vertical_length = meta_info_dict["slice_vertical_length"]
        Slice.slice_pitch = Bump.bump_width = Bump.get_bump_width()


    @staticmethod
    def init_chiplets(chiplets_dict): 
        
        chiplets = []
        name_to_object_dict = {}

        for chiplet in chiplets_dict: 
            new_chiplet = Chiplet(chiplet["name"], chiplet["logic_x_extension"], chiplet["logic_y_extension"])
            chiplets.append(new_chiplet)

            name_to_object_dict[new_chiplet.name] = new_chiplet

        Connection.name_to_object_dict = name_to_object_dict

        return chiplets 

    
    @staticmethod 
    def init_connections(connections_dict, chiplets): 

        connections = []

        for connection in connections_dict:
            connections.append(Connection(connection["sender"], connection["receiver"], connection["bandwidth"]))

        InputReaderHelper.set_local_connections(connections, chiplets)

        return connections


    @staticmethod
    def set_local_connections(connections, chiplets): 
        for connection in connections: 
            connection.sender.connections.append(connection)
            connection.receiver.connections.append(connection)
        InputReaderHelper.sort_local_connections(chiplets)


    @staticmethod
    def sort_local_connections(chiplets): 
        for chiplet in chiplets: 
            chiplet.connections.sort(reverse=True, key=InputReaderHelper.bandwidth)
    

    @staticmethod
    def bandwidth(connection): 
        return connection.bandwidth
