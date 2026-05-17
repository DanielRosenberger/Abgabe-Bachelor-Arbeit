import sys
import math
from placement.maker import DieMaker
from placement.components import Slice, Grid 
# THIS CODE MAPS USER INPUT TO SMALLER NUMBERS TO INCREASE EFFICIENCY.
from placement.bump import Bump
from placement.json_writer import JsonWriter

class Minimizer:
     
    biggest_divisor = sys.maxsize
    
    
    def get_biggest_divisor(original_number): 
          
          legal_rounding_error = 0.075 # is interpreted proportionally
          current_divisor = 2

          while current_divisor < original_number: 
               
            if current_divisor > Minimizer.biggest_divisor: 
                    break
            

            approximate_number = math.ceil(original_number/current_divisor)
            approximate_number *= current_divisor

            rounding_error = ( approximate_number/original_number ) - 1
            #print(f"Number: {original_number}, Divisor: {current_divisor}, error: {rounding_error}")


            if rounding_error > legal_rounding_error: 

                print("ERGEBNIS: ", current_divisor-1)
                Minimizer.biggest_divisor = min( Minimizer.biggest_divisor, current_divisor-1 ) 
                break

            current_divisor += 1


class Reverser: 
     
    @staticmethod
    def rebuild_original_dimensions(grid, chiplets):
    
        Slice.vertical_length = Slice.original_vertical 
        Slice.aligned_length = Slice.original_aligned
        Slice.slice_pitch = Bump.bump_width = Bump.get_bump_width()
        print("Slice Vertical Rest nach get_bump_width: ", Slice.vertical_rest)

        print("Slice-Maße: ", Slice.aligned_length, Slice.vertical_length)

        for chiplet in chiplets: 
            for connection in chiplet.connections: 
                # avoids problem that best combination is overwritten. 
                connection.sender_slice_center = -1
                connection.receiver_slice_center = -1 

            chiplet.logic_x_extension = chiplet.original_x_extension 
            chiplet.logic_y_extension = chiplet.original_y_extension  
            
            if chiplet.rotations % 2 == 1:
                chiplet.logic_x_extension = chiplet.original_y_extension 
                chiplet.logic_y_extension = chiplet.original_x_extension

            chiplet.slice_information = (Slice.aligned_length, Slice.vertical_length, Slice.slice_pitch)
            chiplet.set_relative_slice_centers()
            print(f"{chiplet.name} hat folgende relativen Slice-centers: ")
            print(chiplet.relative_slice_centers)
            
            
            chiplet.origin = (chiplet.origin[0]*Minimizer.biggest_divisor, chiplet.origin[1]*Minimizer.biggest_divisor)

            #print(f"{chiplet.name} has this origin: {chiplet.origin}")
            #print(f"{chiplet.name} has these relative slice-centers: {chiplet.relative_slice_centers}")
            #print("")
            #print(f"{chiplet.name} has these absolute slice-centers: {chiplet.absolute_slice_centers}")
            #print("")

        DieMaker.set_die_dimensions(chiplets)

        # find smallest coordinates to move chiplets to edge (and later minimize grid)
        smallest_x = sys.maxsize
        smallest_y = sys.maxsize
        for chiplet in chiplets:
            if chiplet.origin[0] < smallest_x: 
                smallest_x = chiplet.origin[0]
            if chiplet.origin[1] < smallest_y: 
                smallest_y = chiplet.origin[1]

        delta_x = smallest_x - math.ceil(1.3*JsonWriter.horizontal_width)#chiplet.slice_information[1]
        delta_y = smallest_y - math.ceil(1.3*JsonWriter.horizontal_width)#chiplet.slice_information[1]

        # now move chiplets to edge
        for chiplet in chiplets: 
            print("old_origin: ", chiplet.origin)
            chiplet.origin = (chiplet.origin[0]-delta_x, chiplet.origin[1]-delta_y)
            print("new_origin: "), chiplet.origin
            print("")

        # absolute slice centers depend on set_die_dimensions()
        for chiplet in chiplets: 
            chiplet.set_absolute_slice_centers() 
            print(f"{chiplet.name} hat folgende absoluten Slice-Centers: ")
            print(chiplet.absolute_slice_centers)
            print("")

        # find minimal grid length
        biggest_coordinate = 0
        for chiplet in chiplets: 
            biggest_x = chiplet.origin[0] + chiplet.die_x_extension-1
            biggest_y = chiplet.origin[1] + chiplet.die_y_extension-1 
            biggest_coordinate = max(biggest_coordinate, max(biggest_x, biggest_y)) + JsonWriter.horizontal_width
        
        new_grid = Grid(biggest_coordinate+1+chiplets[0].slice_information[1], chiplets)
        #new_grid = Grid(grid.grid_length*Minimizer.biggest_divisor, chiplets)

        return new_grid