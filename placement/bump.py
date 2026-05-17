
from placement.components import Slice 


class ConnectionToBumpConverter: 


    @staticmethod
    def create_bumps(connections): 

        Bump.set_bump_pattern()
        Bump.set_bump_width_and_pitch()

        for connection in connections: 
            if len(connection.sender_slices) != len(connection.receiver_slices): 
                print("ACHTUNG: Anzahl Sender und Empfaenger unterscheiden sich!")
            for i in range(len(connection.sender_slices)): 

                sender_bumps = ConversionHelper.slice_to_bumps(connection.sender_slices[i])
                receiver_bumps = ConversionHelper.slice_to_bumps(connection.receiver_slices[i])

                receiver_bumps = ConversionHelper.mirror_bumps(receiver_bumps)

                bumps_pairs = list(zip(sender_bumps, receiver_bumps))

                connection.bump_pair_lists.append(bumps_pairs)



class ConversionHelper:
    @staticmethod
    def mirror_bumps(bumps): 

        mirrored_bumps = []

        # bumps are mirrored row-wise
        for i in range(Bump.bump_pattern[0]): 
            begin = i*Bump.bump_pattern[1]
            end = begin + Bump.bump_pattern[1]

            new_part = bumps[begin:end]
            new_part.reverse()
            
            mirrored_bumps = mirrored_bumps + new_part

        return mirrored_bumps


    @staticmethod
    def slice_to_bumps(slice): 

        bumps = []

        # SOLL: Reihenfolge: 20 Kommunikation-Bumps von außen nach innen, 10 Strombumps

        if slice.side == 0: 
            bumps = ConversionHelper.vertical_slice_to_bumps(slice)
        elif slice.side == 1: 
            bumps = ConversionHelper.horizontal_slice_to_bumps(slice)
            bumps.reverse()
        elif slice.side == 2: 
            bumps = ConversionHelper.vertical_slice_to_bumps(slice)
            bumps.reverse()
        elif slice.side == 3: 
            # REIHENFOLGE PASST HIER SCHON
            bumps = ConversionHelper.horizontal_slice_to_bumps(slice)
        else: 
            raise ValueError()

        return bumps


    @staticmethod
    def horizontal_slice_to_bumps(slice): 
        
        bumps = []

        for n in range(Bump.bump_pattern[0]): 
                for m in range(Bump.bump_pattern[1]): 

                    x1 = slice.x_range[0] + Slice.aligned_rest//2 + m * (Bump.bump_width + Bump.bump_pitch) # 
                    x2 = x1 + (Bump.bump_width - 1)

                    y1 = slice.y_range[0] + Slice.vertical_rest//2 + n * (Bump.bump_width + Bump.bump_pitch) # 
                    y2 = y1 + (Bump.bump_width-1)

                    bumps.append(Bump((x1,x2),(y1,y2)))

        return bumps 


    @staticmethod
    def vertical_slice_to_bumps(slice): 

        bumps = []

        for n in range(Bump.bump_pattern[0]): 
                for m in range(Bump.bump_pattern[1]): 

                    x1 = slice.x_range[0] + Slice.vertical_rest//2 + n * (Bump.bump_width + Bump.bump_pitch) # 
                    x2 = x1 + (Bump.bump_width - 1)

                    y1 = slice.y_range[0] + Slice.aligned_rest//2 + m * (Bump.bump_width + Bump.bump_pitch) # 
                    y2 = y1 + (Bump.bump_width-1)

                    bumps.append(Bump((x1,x2),(y1,y2)))

        return bumps



class Bump: 

    bump_width = -1 
    bump_pitch = -1 

    bump_pattern = None 

    def __init__(self, x_range, y_range):
        self.x_range = x_range
        self.y_range = y_range

        # simplification for routing 
        self.position = (  (x_range[0] + x_range[1]) // 2  ,  (y_range[0] + y_range[1]) // 2  )


    @staticmethod
    def get_bump_width(): 
        Bump.set_bump_pattern()
        Bump.set_bump_width_and_pitch()

        return Bump.bump_width

    @staticmethod
    def set_bump_pattern(): 

        bump_patterns = [
            (1,30),
            (2,15),
            (3,10),
            (5,6)
        ]

        best_pattern = None 
        biggest_bump_space = 0

        # Choose the pattern that maximizes bump dimensions. Slice-Dimensions were set before-hand. 
        for pattern in bump_patterns: 

            # Compute, how big you can make a bump along an axis with a given pattern.
            bump_width_vertical = Bump.get_bump_space(Slice.vertical_length, pattern[0])
            bump_width_aligned = Bump.get_bump_space(Slice.aligned_length, pattern[1])
            #bump_space_vertical = Bump.get_bump_space(Slice.vertical_length, pattern[0])
            #bump_space_aligned = Bump.get_bump_space(Slice.aligned_length, pattern[1])

            # The smaller result limits the maximum bump dimensions. The bumps are supposed to be symmetrical. 
            #current_bump_space = min(bump_space_aligned, bump_space_vertical)
            current_bump_space = min(bump_width_aligned, bump_width_vertical)

            # The pattern with the maximum bump dimensions is chosen. 
            if current_bump_space > biggest_bump_space: 
                biggest_bump_space = current_bump_space
                best_pattern = pattern

        Bump.bump_pattern = best_pattern


    @staticmethod
    def get_bump_space(slice_dim, no_of_bumps): 
        return slice_dim/(3*no_of_bumps)


    @staticmethod
    def set_bump_width_and_pitch(): 

        # As the bump pitch is twice the bump width, one dimension of the "bumps space" is defined by (2*bumps - 1) * bump_width

        #Bump.bump_width = Slice.vertical_length // (3*Bump.bump_pattern[0]-2)
        # Bump.bump_width = min( Bump.bump_width, Slice.aligned_length // (3*Bump.bump_pattern[1]-2) )
        
        Bump.bump_width = Slice.vertical_length // (3*Bump.bump_pattern[0])
        Bump.bump_width = min( Bump.bump_width, Slice.aligned_length // (3*Bump.bump_pattern[1]) )

        if Bump.bump_width <= 0: 
            print("ACHTUNG: Slices sind zu klein für Bump-Platzierung")

        Bump.bump_pitch = 2 * Bump.bump_width

        Slice.vertical_rest = Slice.vertical_length - ((3*Bump.bump_pattern[0]-2) * Bump.bump_width) # vorher % statt - 
        Slice.aligned_rest = Slice.aligned_length - ((3*Bump.bump_pattern[1]-2) * Bump.bump_width) # vorher % statt - 
        print("vertical_rest: ", Slice.vertical_rest)
        print("aligned rest: ", Slice.aligned_rest)
