from placement.position_finder import PositionFinder, Helper
from placement.components import Slice
from placement.bump import ConnectionToBumpConverter, Bump
from placement.minimizer import Reverser
from placement.offset_eliminator import OffsetEliminator

class Placer: 

    @staticmethod
    def place_components(grid, chiplets, connections): 

        ChipletPlacer.place_chiplets(grid, chiplets)

        # Hier müssen alle slice_center gesetzt sein
        #print("Test: Sind alle Slice-Center gesetzt?")
       # for chiplet in chiplets:
           # for connection in chiplet.connections: 
                
                #print(f"connections von {chiplet.name}")
                #print(f"sender_slice_center: {connection.sender_slice_center}")
                #print(f"receiver_sice_center: {connection.receiver_slice_center}")
                #print("")

        grid = Reverser.rebuild_original_dimensions(grid, chiplets)
        
        for chiplet in chiplets: 
            ChipletPlacerHelper.place_die(grid, chiplet)
            ChipletPlacerHelper.place_logic(grid, chiplet)

            Helper.set_slices(chiplet)
        
        SlicePlacer.place_all_slices(grid, chiplets) 
        BumpPlacer.place_all_bumps(grid, connections)

        return grid 


class ChipletPlacer: 
    
    min_gap = 0

    @staticmethod
    def place_chiplets(grid, chiplets):
        #Bump.set_bump_pattern() # auskommentiren?
        #Bump.set_bump_width_and_pitch()
        for chiplet in chiplets: 
            print("PLACE CHIPLET: ", chiplet.name)

            PositionFinder.set_position(grid, chiplet)
            
            ChipletPlacerHelper.place_die(grid,chiplet)
            ChipletPlacerHelper.place_logic(grid, chiplet)

            print("bump_pitch: ", Bump.bump_pitch)
            ChipletPlacerHelper.set_minimum_gap(grid, chiplet, ChipletPlacer.min_gap)
            chiplet.placed = True
        
        # Am Schluss alle Werte==-1 zurücksetzen. 
        #Helper.del_minimum_gap(grid)   



class ChipletPlacerHelper: 

    @staticmethod
    def del_minimum_gap(grid): 
        for x in range(0, grid.grid_length): 
            for y in range(0, grid.grid_length): 

                if grid.matrix[y,x] == -1: 
                    grid.matrix[y,x] = 0


    @staticmethod
    def set_minimum_gap(grid, chiplet, min_gap): 

        # Punkte links-unten, hier schon mindestabstand einplanen
        left_bottom = (chiplet.origin[0]-min_gap, chiplet.origin[1]-min_gap)
        right_top = (chiplet.origin[0]+chiplet.die_x_extension-1+min_gap, chiplet.origin[1]+chiplet.die_y_extension-1+min_gap)

        print(f"Origin: {chiplet.origin}, Left_bottom: {left_bottom}, right_top: {right_top}")
        # top and bottom 
        for x in range(left_bottom[0], right_top[0]+1): 
            for index in range(0, min_gap): 
                
                if x < 0 or x >= grid.grid_length: 
                    continue
                
                if left_bottom[1]+index >= 0 and left_bottom[1]+index < grid.grid_length: 
                    if grid.matrix[left_bottom[1]+index,x] == 0:
                        grid.matrix[left_bottom[1]+index,x] = -1
                
                if right_top[1]+index >= 0 and right_top[1]+index < grid.grid_length: 
                    if grid.matrix[right_top[1]-index, x] == 0: 
                        grid.matrix[right_top[1]-index, x] = -1 
                
        # left and right 
        for y in range(left_bottom[1], right_top[1]+1): 
            for index in range(0, min_gap):

                if y < 0 or y >= grid.grid_length: 
                    continue

                if left_bottom[0]+index >= 0 and left_bottom[0]+index < grid.grid_length: 
                    if grid.matrix[y, left_bottom[0]+index] == 0:
                        grid.matrix[y, left_bottom[0]+index] = -1
                if right_top[0]+index >= 0 and right_top[0]+index < grid.grid_length:  
                    if grid.matrix[y, right_top[0]-index] == 0:
                        grid.matrix[y, right_top[0]-index] = -1 


    @staticmethod
    def place_die(grid, chiplet): 
        
        x1 = chiplet.origin[0]
        y1 = chiplet.origin[1]

        x2 = x1 + chiplet.die_x_extension-1
        y2 = y1 + chiplet.die_y_extension-1

        print("Die-Maße: ", x1, x2, y1, y2)
        for x in range(x1, x2+1): 
            for y in range(y1, y2+1): 
                grid.matrix[y,x] = 1


    @staticmethod
    def place_logic(grid, chiplet): 
        x1 = chiplet.origin[0] + chiplet.max_offset # von links
        y1 = chiplet.origin[1] + chiplet.max_offset # von unten

        x2 = x1 + chiplet.logic_x_extension-1
        y2 = y1 + chiplet.logic_y_extension-1

        for x in range(x1, x2+1): 
            for y in range(y1, y2+1): 
                grid.matrix[y,x] = 2



class SlicePlacer: 


    @staticmethod
    def place_all_slices(grid, chiplets): 

        #SlicePlacer.alle_vorhanden(chiplets)

        OffsetEliminator.make_slices_parallel(chiplets)      
         
        
        for chiplet in chiplets: 
            for connection in chiplet.connections: 

                if chiplet.name == connection.sender.name: 
                    connection.sender_slices = Slice.create_slices(chiplet, connection, connection.sender_slice_center)
                    for slice in connection.sender_slices: 
                        SlicePlacer.place_slice(grid, slice, 3)
                elif chiplet.name == connection.receiver.name: 
                    connection.receiver_slices = Slice.create_slices(chiplet, connection, connection.receiver_slice_center)
                    for slice in connection.receiver_slices: 
                        SlicePlacer.place_slice(grid, slice, 4)
                else: 
                    raise ValueError()


    @staticmethod
    def alle_vorhanden(chiplets): 

        print("WURDEN ALLE SLICES GESETZT?")
        for chiplet in chiplets: 
            for connection in chiplet.connections: 
                
                print("Verbindungen von ", chiplet.name)
                print(f"Sender: {connection.sender.name}, Receiver: {connection.receiver.name}")
                print(f"Sender-Center gesetzt: {connection.sender_slice_center != None}")
                print(f"Receiver-Center gesetzt: {connection.receiver_slice_center != None}")

                print("")
    


    @staticmethod
    def place_slice(grid, slice, ID): 
        for x in range(slice.x_range[0], slice.x_range[1]+1): 
            for y in range(slice.y_range[0], slice.y_range[1]+1): 
                grid.matrix[y,x] = ID


class BumpPlacer: 

    @staticmethod
    def place_all_bumps(grid, connections): 

        ConnectionToBumpConverter.create_bumps(connections)

        for connection in connections: 
            for bump_pair_list in connection.bump_pair_lists: 
                for bump_pair in bump_pair_list: 

                    BumpPlacer.place_bump(grid, bump_pair[0])
                    BumpPlacer.place_bump(grid, bump_pair[1])

    @staticmethod
    def place_bump(grid, bump): 

        for x in range(bump.x_range[0], bump.x_range[1]+1): 
            for y in range(bump.y_range[0], bump.y_range[1]+1): 

                grid.matrix[y,x] = 2