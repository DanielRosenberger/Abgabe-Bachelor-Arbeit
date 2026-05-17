import sys

class ChipletSorter: 

    @staticmethod
    def sort_chiplets(chiplets): 
        SorterHelper.set_sorting_scores(chiplets)
        chiplets.sort(reverse=True, key=SorterHelper.get_key)


class SorterHelper: 

    @staticmethod
    def get_key(chiplet): 
        return chiplet.sorting_score


    @staticmethod
    def set_sorting_scores(chiplets): 
        SorterHelper.add_area(chiplets)
        SorterHelper.add_no_of_connections(chiplets)
        SorterHelper.add_bandwidth(chiplets)


    @staticmethod
    def add_area(chiplets): 
        min_area, max_area = SorterHelper.get_min_max_area(chiplets)
        for chiplet in chiplets: 
            chiplet.sorting_score += SorterHelper.normalize(min_area, max_area, chiplet.die_area)    


    @staticmethod
    def add_no_of_connections(chiplets):
        min_conn, max_conn = SorterHelper.get_min_max_connections(chiplets)
        for chiplet in chiplets: 
            chiplet.sorting_score += SorterHelper.normalize(min_conn, max_conn, len(chiplet.connections))


    @staticmethod
    def add_bandwidth(chiplets): 
        min_bandwidth, max_bandwidth = SorterHelper.get_min_max_bandwidth(chiplets)
        for chiplet in chiplets: 
            chiplet.sorting_score += SorterHelper.normalize(min_bandwidth, max_bandwidth, chiplet.cumulative_bandwidth)
    

    @staticmethod
    def normalize(minimum, maximum, number): 
        enumerator = number-minimum
        denominator = maximum - minimum

        if denominator == 0: 
            return 0
        
        return enumerator/denominator
    

    @staticmethod
    def get_min_max_area(chiplets): 
        minimum = sys.maxsize
        maximum = 0

        for chiplet in chiplets: 
            minimum = min(minimum, chiplet.die_area)
            maximum = max(maximum, chiplet.die_area)

        return minimum, maximum

    @staticmethod
    def get_min_max_connections(chiplets): 
        minimum = sys.maxsize
        maximum = 0

        for chiplet in chiplets: 
            minimum = min(minimum, len(chiplet.connections))
            maximum = max(maximum, len(chiplet.connections))

        return minimum, maximum
    
    
    @staticmethod
    def get_min_max_bandwidth(chiplets): 
        minimum = sys.maxsize
        maximum = 0

        for chiplet in chiplets: 
            chiplet.set_cumulative_bandwidth()
            minimum = min(minimum, chiplet.cumulative_bandwidth)
            maximum = max(maximum, chiplet.cumulative_bandwidth)

        return minimum, maximum
    

class ConnectionSorter: 


    @staticmethod
    def sort_connections(connections): 
        ConnectionSorter.set_sorting_scores(connections)
        connections.sort(reverse=True, key=ConnectionSorter.get_score)
    @staticmethod
    def get_score(connection): 
        return connection.score

    @staticmethod
    def set_sorting_scores(connections): 
        ConnectionSorter.add_distance(connections)
        ConnectionSorter.add_no_of_slices(connections)


    @staticmethod
    def add_distance(connections): 

        min_distance = ConnectionSorter.get_min_distance(connections)
        max_distance = ConnectionSorter.get_max_distance(connections)

        for connection in connections: 
            connection.score += SorterHelper.normalize(min_distance, max_distance, connection.manhattan_distance)

    @staticmethod
    def add_no_of_slices(connections): 

        min_number = ConnectionSorter.get_min_no_of_slices(connections)
        max_number = ConnectionSorter.get_max_no_of_slices(connections)

        for connection in connections: 
            connection.score += SorterHelper.normalize(min_number, max_number, connection.number_of_slices)
        

    @staticmethod
    def get_min_distance(connections): 
        min_distance = sys.maxsize

        for connection in connections: 
            min_distance = min(min_distance, connection.manhattan_distance)
        
        return min_distance

    @staticmethod
    def get_max_distance(connections):
        max_distance = 0

        for connection in connections: 
            max_distance = max(max_distance, connection.manhattan_distance)
        
        return max_distance
    
    @staticmethod
    def get_min_no_of_slices(connections):
        min_number = sys.maxsize

        for connection in connections: 
            min_number = min(min_number, connection.number_of_slices)
        
        return min_number
    
    @staticmethod
    def get_max_no_of_slices(connections):
        max_number = 0

        for connection in connections: 
            max_number = max(max_number, connection.number_of_slices)
        
        return max_number