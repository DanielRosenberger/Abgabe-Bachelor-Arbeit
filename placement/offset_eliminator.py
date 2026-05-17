# Purpose is to ensure that slice_pairs are positioned in a parallel way, without offset. 
# for efficiency they are first placed only roughly optimal. 
import math
class OffsetEliminator: 

    @staticmethod
    def make_slices_parallel(chiplets): 

        #print("Offset Eliminator - Check if all centers are set")

        #for chiplet in chiplets: 
        #    for connection in chiplet.connections: 
                #print("sender and receiver slice center: ", connection.sender_slice_center, connection.receiver_slice_center)


        for chiplet in chiplets: 
            for connection in chiplet.connections: 

                slice_center = None
                other_slice_center = None

                if connection.sender.name == chiplet.name: 
                    slice_center = connection.sender_slice_center
                    other_slice_center = connection.receiver_slice_center
                elif connection.receiver.name == chiplet.name: 
                    slice_center = connection.receiver_slice_center
                    other_slice_center = connection.sender_slice_center
                else: 
                    raise ValueError()
                
                #print("Slice_centers in make_slices_parallel: ", slice_center, other_slice_center)

                side = OffsetEliminator.get_side(chiplet, slice_center)
                slices_on_same_side = OffsetEliminator.get_slices_on_same_side(chiplet, side, slice_center)
                print(f"{slice_center} has these slices on same side: {slices_on_same_side}")

                # SHIFT SLICE IN DIRECTION OF CORRESPONDING SLICE
                if side == 0 or side == 2: # left/right
                    new_slice_center = OffsetEliminator.shift_in_y_direction(chiplet, slice_center, other_slice_center, slices_on_same_side, side)
                elif side == 1 or side == 3: # top/bottom 
                    new_slice_center = OffsetEliminator.shift_in_x_direction(chiplet, slice_center, other_slice_center, slices_on_same_side, side)
                else: 
                    raise ValueError()
    
                # ASSIGN NEW SLICE_CENTER
                if connection.sender.name == chiplet.name: 
                    connection.sender_slice_center = new_slice_center
                else: 
                    connection.receiver_slice_center = new_slice_center


    @staticmethod
    def get_slices_on_same_side(chiplet, side, slice_center): 
        
        slices = []

        for connection in chiplet.connections: 
            other_center = None

            if connection.sender.name == chiplet.name: 
                other_center = connection.sender_slice_center
            elif connection.receiver.name == chiplet.name: 
                other_center = connection.receiver_slice_center
            else: 
                raise ValueError()
        
            if other_center != None: 
                if OffsetEliminator.get_side(chiplet, other_center) == side: 
                    if slice_center[0] != other_center[0] or slice_center[1] != other_center[1]: 
                        
                        slices.append(other_center)
            else: 
                print("get_slices_on_same_side - other_center == None!")                           
        
        return slices


    @staticmethod
    def shift_in_y_direction(chiplet, slice_center, other_slice_center, slices_on_same_side, side): 
        
        if chiplet.name == "C3": 
            print(f"C3 hat den Slice {slice_center} und möchte in Richtung {other_slice_center} verschoben werden")

        #counter = 2*chiplet.slice_information[1] # aligned_length
        if side%2==0: 
            counter = chiplet.logic_y_extension
        else: 
            counter = chiplet.logic_x_extension

        while counter >= 0: 
            
            if slice_center[1] == other_slice_center[1]: 
                if chiplet.name == "C3": 
                    print(f"Abbruch wegen ERREICHT - C3 neuer slice_center: {slice_center}")
                return slice_center

            new_slice_center = None 

            if slice_center[1] > other_slice_center[1]: 
                new_slice_center = (slice_center[0], slice_center[1]-1)
            else: 
                new_slice_center = (slice_center[0], slice_center[1]+1)

            if not OffsetEliminator.is_legal(chiplet, new_slice_center, slices_on_same_side, side): 
                
                if chiplet.name == "C3": 
                    print(f"Abbruch wegen NICHT LEGAL - C3 neuer slice_center: {slice_center}")
                return slice_center
            else: 
                slice_center = new_slice_center

            counter -= 1
        
        if chiplet.name == "C3": 
            print(f"C3 neuer slice_center: {slice_center}")

        return slice_center

    @staticmethod
    def shift_in_x_direction(chiplet, slice_center, other_slice_center, slices_on_same_side, side): 
        
        #counter = 2*chiplet.slice_information[1] # aligned_length
        if side%2==0: 
            counter = chiplet.logic_y_extension
        else: 
            counter = chiplet.logic_x_extension

        while counter >= 0: 

            if slice_center[0] == other_slice_center[0]: 
                return slice_center

            new_slice_center = None 

            if slice_center[0] > other_slice_center[0]: 
                new_slice_center = (slice_center[0]-1, slice_center[1])
            else: 
                new_slice_center = (slice_center[0]+1, slice_center[1])

            if not OffsetEliminator.is_legal(chiplet, new_slice_center, slices_on_same_side, side): 
                return slice_center
            else: 
                slice_center = new_slice_center
    
            counter -= 1
        
        return slice_center


    @staticmethod
    def is_legal(chiplet, slice_center, slices_on_same_side, side): 
        
        minimum_distance = chiplet.slice_information[2] + chiplet.slice_information[0] #pitch and aligned_length

        # get relevant corners
        bottom_left = (chiplet.origin[0] + chiplet.max_offset, chiplet.origin[1] + chiplet.max_offset)
        bottom_right = (chiplet.origin[0] + chiplet.max_offset + (chiplet.logic_x_extension-1), chiplet.origin[1] + chiplet.max_offset)
        top_left = (chiplet.origin[0] + chiplet.max_offset, chiplet.origin[1] + chiplet.max_offset + (chiplet.logic_y_extension-1))
        top_right = (chiplet.origin[0] + chiplet.max_offset + (chiplet.logic_x_extension-1), chiplet.origin[1] + chiplet.max_offset + (chiplet.logic_y_extension-1))

        if chiplet.name == "C3": 
            print(f"Bottom_left: {bottom_left}, bottom_right: {bottom_right}, top_left: {top_left}, top_right: {top_right}")
        for slice in slices_on_same_side: 
            
            # check for minimum distance
            if (abs(slice[0]-slice_center[0]) + abs(slice[1]-slice_center[1])) < minimum_distance: 
                if chiplet.name == "C3": 
                    print("IS NOT LEGAL wegen Unterschreitung von Mindestabstand")
                return False 
            
        # without slice_pitch for this purpose
        minimum_distance = math.floor(chiplet.slice_information[0]//2)

        # Check, if slice exceeds chiplet edge.  
        if side == 0: 
            if slice_center[1]-minimum_distance < bottom_left[1]: 
                if chiplet.name == "C3": 
                    print(f"{slice_center} IS NOT LEGAL wegen Überschreitung von bottom_left")
                return False 
            if slice_center[1]+minimum_distance > top_left[1]: 
                if chiplet.name == "C3": 
                    print(f"{slice_center} IS NOT LEGAL wegen Überschreitung von top_left")
                return False 
        elif side == 1: 
            if slice_center[0]-minimum_distance < top_left[0]: 
                if chiplet.name == "C3": 
                    print(f"{slice_center} IS NOT LEGAL wegen Überschreitung von top_left")
                return False 
            if slice_center[0]+minimum_distance > top_right[0]: 
                if chiplet.name == "C3": 
                    print(f"{slice_center} IS NOT LEGAL wegen Überschreitung von top_right")
                return False
        elif side == 2: 
            if slice_center[1]-minimum_distance < bottom_left[1]: 
                if chiplet.name == "C3": 
                    print(f"{slice_center} IS NOT LEGAL wegen Überschreitung von bottom_left")
                return False 
            if slice_center[1]+minimum_distance > top_left[1]: 
                if chiplet.name == "C3": 
                    print(f"{slice_center} IS NOT LEGAL wegen Überschreitung von top_left")
                return False 
        elif side == 3: 
            if slice_center[0]-minimum_distance < top_left[0]: 
                if chiplet.name == "C3": 
                    print(f"{slice_center} IS NOT LEGAL wegen Überschreitung von top_left")
                return False 
            if slice_center[0]+minimum_distance > top_right[0]: 
                if chiplet.name == "C3": 
                    print(f"{slice_center} IS NOT LEGAL wegen Überschreitung von top_right")
                return False
        else: 
            raise ValueError()

        return True



    @staticmethod
    def get_side(chiplet, slice_center): 

        bottom_left = (chiplet.origin[0] + chiplet.max_offset, chiplet.origin[1] + chiplet.max_offset)
        top_right = (chiplet.origin[0] + chiplet.max_offset + (chiplet.logic_x_extension-1), chiplet.origin[1] + chiplet.max_offset + (chiplet.logic_y_extension-1))

        #print("get-side - bottom_left: ", bottom_left)
        #print("get_side - top_right: ", top_right)
        #print("get_side - slice_center: ", slice_center)


        if slice_center[0] < bottom_left[0]: 
         #   print("Seite ist links")
          #  print("")
            return 0
        elif slice_center[1] > top_right[1]: 
           # print("Seite ist oben")
            #print("")
            return 1
        
        elif slice_center[0] > top_right[0]: 
            #print("Seite ist rechts")
            #print("")
            return 2
        elif slice_center[1] < bottom_left[1]: 
            #print("Seite ist unten")
            #print("")
            return 3
        else: 
            raise ValueError()