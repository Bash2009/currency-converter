from PySide6.QtWidgets import QWidget, QVBoxLayout
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt import NavigationToolbar2QT
from matplotlib.figure import Figure
from datetime import datetime
import mplcursors as mplc


class PlotWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.toolbar = NavigationToolbar2QT(self.canvas, self)

        layout = QVBoxLayout(self)
        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)

        self.ax = self.figure.add_subplot(111)

    def plot_rates(self, data, pair):
        self.ax.clear()

        quotes = data["quotes"]
        items = sorted(quotes.items())

        dates = [datetime.strptime(d, "%Y-%m-%d") for d, _ in items]
        rates = [v[pair] for _, v in items]

        line, = self.ax.plot(
            dates,
            rates,
            linewidth=2
        )
        self.ax.set_title(f"{pair} Historical Rates")
        self.ax.set_xlabel("Date")
        self.ax.set_ylabel(pair)
        self.ax.grid(True, linestyle="--", alpha=0.5)
        self.ax.tick_params(axis="x", rotation=45)
        mplc.cursor(line, hover=True)
        self.figure.tight_layout()
        self.canvas.draw()
