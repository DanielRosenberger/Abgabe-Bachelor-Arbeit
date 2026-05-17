import math
from placement.components import Slice
from placement.components import Grid

class DieMaker: 

    @staticmethod 
    def set_die_dimensions(chiplets): 
        print("SET DIE DIMENSIONS")
        for chiplet in chiplets: 
            capacities = [math.floor((chiplet.logic_y_extension+Slice.slice_pitch)/(Slice.aligned_length+Slice.slice_pitch)), math.floor((chiplet.logic_x_extension+Slice.slice_pitch)/(Slice.aligned_length+Slice.slice_pitch)),math.floor((chiplet.logic_y_extension+Slice.slice_pitch)/(Slice.aligned_length+Slice.slice_pitch)), math.floor((chiplet.logic_x_extension+Slice.slice_pitch)/(Slice.aligned_length+Slice.slice_pitch))]
            print("capacities in set_die_dimensions: ", capacities)
            capacity = sum(capacities)
            print("sum: ", capacity)
#            print(f"Capacitiy of {chiplet.name} is {capacity}")
            
            if len(chiplet.connections) > capacity: 
                raise ValueError("Verbindungen passen nicht an den Chiplet")
            
            if len(chiplet.connections) != 0: 
                
                chiplet.max_offset = chiplet.connections[0].number_of_slices * Slice.vertical_length + (chiplet.connections[0].number_of_slices-1) * Slice.slice_pitch
            
            chiplet.die_x_extension = chiplet.logic_x_extension + 2* chiplet.max_offset
            chiplet.die_y_extension = chiplet.logic_y_extension + 2* chiplet.max_offset

            chiplet.die_area = chiplet.die_x_extension * chiplet.die_y_extension

   

class GridMaker: 
    @staticmethod
    def make_grid(chiplets, empty_space_factor=0.7): 
        
        grid_length = GridLength.compute_grid_length(chiplets, empty_space_factor)
        return Grid(grid_length, chiplets)


class GridLength: 

    @staticmethod
    def compute_grid_length(chiplets, empty_space_factor): 

        empty_space_factor = 0.8

        total_area = GridLength.total_die_area(chiplets) * ((1-empty_space_factor)**-1)

        grid_length = math.ceil(math.sqrt(total_area))

        print("GRID_LENGTH: ", grid_length)
        return grid_length


    @staticmethod
    def total_die_area(chiplets): 
        
        sum = 0

        for chiplet in chiplets: 
            sum += chiplet.die_area
        
        return sum
