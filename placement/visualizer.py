
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap


class Visualizer:


    @staticmethod
    def visualize(grid):

        colors = ['white', 'grey', 'black', 'yellow', 'blue']
        cmap = ListedColormap(colors)

        fig, ax = plt.subplots()

        img = ax.imshow(
            grid.matrix,
            cmap=cmap,
            vmin=0,
            vmax=4,
            interpolation="nearest"  
        )

        cbar = fig.colorbar(img, ax=ax)
        cbar.set_ticks([0, 1, 2, 3, 4])
        cbar.set_ticklabels([
            'Interposer',
            'Chiplet-Die',
            'Chiplet-Logik',
            'Sender',
            'Empfänger'
        ])

        ax.set_title("Platzierung Chiplets")
        ax.set_xlabel("X")
        ax.set_ylabel("Y")

        plt.tight_layout()

        plt.savefig("static/output.jpg", dpi=150)

        plt.show()

        plt.close(fig)


        
