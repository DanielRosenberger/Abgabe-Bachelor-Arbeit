import math
import heapq
import sys

class AStar:
    
    start = None 
    goal = None

    @staticmethod
    def a_star(matrix, start, goal, start_side): 

        temporary_goal = True
        #AStar.goal = goal 
        AStar.start = start
        

        # ENSURE ROBUSTNESS - BEGIN
        counter = 0
        Path.nearest_position = Path(None, start, start_side)
        Path.lowest_distance = sys.maxsize
        Path.last_lowest_distance = sys.maxsize

        distance = abs(start[0] - goal[0]) + abs(start[1] - goal[1])
        max_counter = distance*distance*5 
        cur_max_counter = distance 
        # ENSURE ROBUSTNESS - END 

        open = [Path(None, start, start_side)]
        closed = set()

        while len(open) > 0: 

            position = heapq.heappop(open)

            # ENSURE ROBUSTNESS - BEGIN
            counter += 1
            if counter%100000==0:
                print("counter: ", counter)
            if counter >= max_counter: 
                path_start = Path.set_successors(position)
                return Path.nearest_position, False
            
            # more wiggle room, if there were was made progress.
            if counter >= cur_max_counter: 
                if Path.lowest_distance < Path.last_lowest_distance: 
                    Path.last_lowest_distance = Path.lowest_distance
                    print(f"set maximum number of iterations from {cur_max_counter} to {10*cur_max_counter}")
                    cur_max_counter *= 5
                else: 
                    path_start = Path.set_successors(position)
                    return Path.nearest_position, False
            # ENSURE ROBUSTNESS - END


            if position.coordinate[0] == AStar.goal[0] and position.coordinate[1] == AStar.goal[1]:
                
                # NEW PART - temporary goal BEGIN
                if temporary_goal: 
                    AStar.goal = goal
                    open = [position]
                    Path.update_costs(open)
                    temporary_goal = False 
                    closed = set()
                # NEW PART - temporary goal END 
                
                else:
                    path_start = Path.set_successors(position)
                    return path_start, True

            AStar.add_neighbors(matrix, position, open, closed)
            closed.add(position.coordinate)

        print("ACHTUNG: Kein Pfad gefunden!")


    @staticmethod
    def add_neighbors(matrix, predecessor, open, closed): 

        for direction in range(4): #predecessor.legal_directions: #
        
            path = Path.maker(matrix, predecessor, direction)

            if path == None: 
                continue

            if path.coordinate in closed:
                continue

            if path != None: 
                heapq.heappush(open, path)
                #print(f"Coordinate {predecessor.coordinate} added {path.coordinate} with distance {path.distance}")


class Path: 

    offset = -1
    nearest_position = None
    lowest_distance = sys.maxsize
    last_lowest_distance = sys.maxsize

    def __init__(self, predecessor, coordinate, direction):
        
        self.predecessor = predecessor
        self.successor = None

        self.coordinate = coordinate
        self.direction = direction 

        
        self.steps = 1
        if predecessor != None: 
            self.steps += predecessor.steps
        self.distance = Path.distance_to_goal(coordinate)
        self.costs = self.steps + 1.1*self.distance

        # for robustness - begin
        if self.distance < Path.lowest_distance: 
            Path.lowest_distance = self.distance
            Path.nearest_position = self
            #print(f"nearest_position has coordinate {self.coordinate} and distance {self.distance}")
        # for robustness - end

        # HANDLING OF LEGAL DIRECTIONS FOR SUCCESSOR. 
        self.legal_directions = []
        
        # This variable signals, what directions are allowed for the next step. 
        self.forbidden_turn = 0

        if predecessor is None: 
            # The first point does not contain a turn of direction. So every direction is allowed.
            #print("predecessor is None ")
            self.legal_directions = [0,1,2,3] 
            self.forbidden_turn = 0 # There was not a turn yet.
            self.segment_length = 1 # First step was taken.
        else: 
            if predecessor.direction == direction:
                #print("same direction")
                self.segment_length = predecessor.segment_length + 1
                if self.segment_length >= 5: 
                    #print("Minimum Segment_length reached")
                    self.forbidden_turn = 0 
                    self.legal_directions = [0,1,2,3]
                else: 
                    #print("Under minimum_segment_length")
                    self.forbidden_turn = predecessor.forbidden_turn 
                    self.legal_directions = predecessor.legal_directions
            
            else: # turn of direction
                self.segment_length = 1
                #print("turn of direction")
                if (predecessor.direction-1)%4 == direction:
                 #   print("to the left")
                    self.forbidden_turn = -1
                    forbidden_direction = (predecessor.direction-1)%4
                elif (predecessor.direction+1)%4 == direction:
                  #  print("to the rights")
                    self.forbidden_turn = 1
                    forbidden_direction = (predecessor.direction+1)%4
                for i in range(4): 
                    if i == forbidden_direction: 
                        continue
                    self.legal_directions.append(i)
        #print("segment_length: ", self.segment_length)



    @staticmethod
    def maker(matrix, predecessor, direction): 

        # no going back
        if predecessor != None: 
            if predecessor.direction == (direction+2)%4: 
                return None 
            
        # get coordinate
        if direction == 0: 
            coordinate = (predecessor.coordinate[0]-1, predecessor.coordinate[1])
        elif direction == 1: 
            coordinate = (predecessor.coordinate[0], predecessor.coordinate[1]+1)
        elif direction == 2: 
            coordinate = (predecessor.coordinate[0]+1, predecessor.coordinate[1])
        elif direction == 3: 
            coordinate = (predecessor.coordinate[0], predecessor.coordinate[1]-1)
        else: 
            raise ValueError()
        
        if not LegalExpert.coordinate_is_legal(matrix, coordinate): 
            return None

        return Path(predecessor, coordinate, direction)
    
    @staticmethod
    def update_costs(open): 
        for position in open: 
            position.distance = position.distance_to_goal(position.coordinate)
            position.costs = position.distance + position.steps


    @staticmethod
    def distance_to_goal(coordinate): 
        return abs(AStar.goal[0]-coordinate[0]) + abs(AStar.goal[1]-coordinate[1])

    def __lt__(self, other):
        return self.costs < other.costs

    @staticmethod
    def set_successors(path_end): 
        
        current = path_end
        successor = None 

        while True: 

            current.successor = successor    

            if current.predecessor == None: 
                
                path_start = current
                return path_start
            
            successor = current
            current = current.predecessor
        

class LegalExpert: 

    @staticmethod
    def coordinate_is_legal(matrix, coordinate): 
        
        if coordinate[0] < 0 or coordinate[1] < 0: 
            return False 
        
        if coordinate[0] >= len(matrix) or coordinate[1] >= len(matrix): 
            return False 
        
        if matrix[coordinate[1], coordinate[0]] != 0: 
            return False 
        
        return True