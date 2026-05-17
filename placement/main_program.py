from placement.input_reader import InputReader
from placement.maker import DieMaker, GridMaker
from placement.grid_placer import Placer #ChipletPlacer, SlicePlacer, BumpPlacer
from placement.visualizer import Visualizer
from placement.json_writer import JsonWriter
from placement.sorter import ChipletSorter
#from placement.minimizer import Reverser
import time


class Main: 

    chiplets_dict = None
    connections_dict = None 
    meta_info_dict = None

    @staticmethod
    def pipeline():
        start_time = time.time()

        chiplets, connections = InputReader.read_input(Main.chiplets_dict, Main.connections_dict, Main.meta_info_dict)

        DieMaker.set_die_dimensions(chiplets)
        # later with original dimensions 0.7 will be used, so the chiplet will definitely fit.
        grid = GridMaker.make_grid(chiplets, empty_space_factor=0.6) 

        ChipletSorter.sort_chiplets(chiplets)

        grid = Placer.place_components(grid, chiplets, connections) # MOST IMPORTANT PART
        
        JsonWriter.write_json(grid, connections)

        end_time = time.time()
        print("Verstrichene Zeit: ", end_time-start_time)

        Visualizer.visualize(grid) 


       

