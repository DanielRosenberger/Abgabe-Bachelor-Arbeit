import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap



class Visualizer: 


    @staticmethod
    def visualize2(matrix): 
        print("Aufruf visualizer")
        plt.imshow(matrix)
        plt.colorbar()
        plt.show()
    
    @staticmethod
    def visualize(matrix, number_of_layers):

        lane_colors = ['#BBF90F', '#6E750E', '#054907',
                       '#F97306', '#FF796C', '#E50000',
                       '#FF81C0', '#C79FEF', '#7E1E9C', 
                       '#AAA662', '#653700', '#DBB40C'
                       ]
        colors = ['white', 'yellow', 'blue'] + lane_colors[:number_of_layers]

        cmap = ListedColormap(colors)

        fig, ax = plt.subplots()

        img = ax.imshow(
            matrix,
            cmap=cmap,
            vmin=0,
            vmax=2+number_of_layers,
            interpolation="nearest"  
        )

        cbar = fig.colorbar(img, ax=ax)
        
        labels = ['Draht über 1 Layer', 'Draht über 2 Layers', 'Draht über 3 Layers', 'Draht über 4 Layers', 'Draht über 5 Layers', 
                  'Draht über 6 Layer', 'Draht über 7 Layers', 'Draht über 8 Layers', 'Draht über 9 Layers', 'Draht über 10 Layers',
                  'Draht über 11 Layers', 'Draht über 12 Layers']
        cbar.set_ticks([0, 1, 2]+list(range(3, 3+number_of_layers)))
        cbar.set_ticklabels([
            'Interposer',
            'Sender',
            'Empfänger'
        ]+labels[:number_of_layers]
        )

        ax.set_title("Routing")
        ax.set_xlabel("X")
        ax.set_ylabel("Y")

        plt.tight_layout()

        plt.savefig("static/output.jpg", dpi=150)

        plt.show()

        plt.close(fig)

