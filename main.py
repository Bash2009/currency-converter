import sys
import os
import json
import requests
import numpy as np
from datetime import datetime
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtWidgets import QMainWindow, QApplication, QComboBox, QPushButton, QLabel, QVBoxLayout, QLineEdit, QWidget, QDateEdit, QMessageBox
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile
from dotenv import load_dotenv
import pandas as pd
from db import init_db, save_rates, get_rates
from graph import PlotWidget
from ui.ui import Ui_CurrencyConverterWindow


load_dotenv()
exchange_key = os.getenv("EXCHANGE_API_KEY")
host_key = os.getenv("EXHOST_API_KEY")
init_db()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.ui = Ui_CurrencyConverterWindow()
        self.ui.setupUi(self)


        self.plot = PlotWidget()
        layout = QVBoxLayout(self.ui.graphWidget)
        layout.addWidget(self.plot)
        self.ui.graphWidget.setLayout(layout)
        layout.addWidget(self.plot)


        self.fromCurrency = "USD"
        self.toCurrency = "AED"
        self.startDate = "2026-01-01"
        self.endDate = "2026-01-01"
        self.historicalBase = "USD"
        self.historicalTo = "AED"

        self.averageRate = 0
        self.highestRate = 0
        self.lowestRate = 0
        self.totalChange = 0
        self.volatility = 0

        
        self.ui.fromCurrencyCombo.currentTextChanged.connect(self.on_from_currency_change)
        self.ui.toCurrencyCombo.currentTextChanged.connect(self.on_to_currency_change)
        self.ui.historicalBaseCurrency.currentTextChanged.connect(self.on_historic_base_change)
        self.ui.historicalToCurrency.currentTextChanged.connect(self.on_historic_to_change)
        self.ui.startDateEdit.dateChanged.connect(self.start_date_change)
        self.ui.endDateEdit.dateChanged.connect(self.end_date_change)
        self.ui.convertButton.clicked.connect(self.convert)
        self.ui.fetchHistoricalButton.clicked.connect(self.fetchHistoricalData)

    # Fetches latest convertion rates and stores in database
    def get_latest_rate(self,base):
        url = f"https://v6.exchangerate-api.com/v6/{exchange_key}/latest/{base}"
        try:
            response = requests.get(url, timeout=10)
            # If request failed
            response.raise_for_status()
            data = response.json()
            save_rates((data["base_code"], json.dumps(data["conversion_rates"]), data["time_last_update_utc"]))
            return data
        except:
            # If offline retrieves any stored rate
            data = get_rates(base)
            if data is None:
                self.show_error("Connect to internet or try again later")
            return data

    # Fetches time series data from exchange.host api
    def get_historic_rates(self, base, to):
        url = "https://api.exchangerate.host/timeframe"
        params = {
            "access_key": host_key,
            "start_date": self.startDate,
            "end_date": self.endDate,
            "source": base,
            "currencies": f"{to},EUR"
        }
        try:
            response = requests.get(url, params= params, timeout=10)
            # If request failed
            response.raise_for_status()
            data = response.json()
            return data
        except Exception as e:
            self.show_error(f"Failed to retrieve data, {e}")

    # Calculates and and shows statistical values
    def show_statistics(self, data, pair):
        # Sorts the rates according to their dates and stores the values
        quotes = data["quotes"]
        items = sorted(quotes.items())
        rates = [v[pair] for _, v in items]
        
        # Get respective values from the list of rates
        self.highestRate = max(rates)
        self.lowestRate = min(rates)
        self.averageRate = np.mean(rates)
        self.volatility = np.std(rates)
        self.totalChange = ((rates[-1] - rates[0])/rates[0]) * 100

        # Displays the statistics in 2 0r 4 decimal places
        if self.highestRate > 0.00:
            self.ui.highestRateLabel.setText(f"{self.highestRate:.2f}")
        else:
            self.ui.highestRateLabel.setText(f"{self.highestRate:.4f}")

        if self.lowestRate > 0.01:
            self.ui.lowestRateLabel.setText(f"{self.lowestRate:.2f}")
        else:
            self.ui.lowestRateLabel.setText(f"{self.lowestRate:.4f}")

        if self.averageRate > 0.01:
            self.ui.averageRateLabel.setText(f"{self.averageRate:.2f}")
        else:
            self.ui.averageRateLabel.setText(f"{self.averageRate:.4f}")

        if self.volatility > 0.01:
            self.ui.volatilityLabel.setText(f"{self.volatility:.2f}")
        else:
            self.ui.volatilityLabel.setText(f"{self.volatility:.4f}")

        if self.totalChange > 0.01:
            self.ui.totalChangeLabel.setText(f"{self.totalChange:.2f}%")
        else:
            self.ui.totalChangeLabel.setText(f"{self.totalChange:.4f}%")
        
    # Fetches the time series data and displays them
    def fetchHistoricalData(self):
        if self.historicalBase == self.historicalTo:
            self.show_error("Can't compare same currency")
            return

        if self.startDate == self.endDate:
            self.show_error("Can't compare between same dates")
            return

        
        start = datetime.strptime(self.startDate,"%Y-%m-%d").date()
        end = datetime.strptime(self.endDate,"%Y-%m-%d").date()
        date_difference = end - start

        if abs(date_difference.days) >= 365:
            self.show_error("Can't compare dates more than 364 days apart.")
            return

        if date_difference.days < 0:
            temp = self.startDate # Temporarily store start date
            self.startDate = self.endDate
            self.endDate = temp

        data = self.get_historic_rates(self.historicalBase,self.historicalTo)
        try:
            # Plots the graph
            self.plot.plot_rates(data, f"{self.historicalBase}{self.historicalTo}")
            # Displays the statistics
            self.show_statistics(data,f"{self.historicalBase}{self.historicalTo}")
        except Exception as e:
            # If it can't plot the graph eg the data fetched was incorrect
            self.show_error(f"Unable to plot graph")

    # Handles the storing of inputed information
    def on_from_currency_change(self, text):
        self.fromCurrency = text[:3]

    def on_to_currency_change(self, text):
        self.toCurrency = text[:3]

    def start_date_change(self, date):
        self.startDate = date.toString("yyyy-MM-dd")

    def end_date_change(self, date):
        self.endDate = date.toString("yyyy-MM-dd")

    def on_historic_base_change(self, text):
        self.historicalBase = text[:3]

    def on_historic_to_change(self, text):
        self.historicalTo = text[:3]

    # Shows a message box in case of error
    def show_error(self, message, parent=None):
        msg = QMessageBox(parent)
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setWindowTitle("Error")
        msg.setText(message)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #f5f7fa;
                font-size: 13px;
            }

            QMessageBox QLabel {
                color: #34495e;
                font-size: 13px;
                padding: 10px;
            }

            QMessageBox QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 24px;
                border-radius: 6px;
                font-size: 13px;
                font-weight: bold;
                min-width: 80px;
                min-height: 25px;
            }

            QMessageBox QPushButton:hover {
                background-color: #2980b9;
            }

            QMessageBox QPushButton:pressed {
                background-color: #21618c;
            }

            QMessageBox QPushButton:default {
                background-color: #27ae60;
            }

            QMessageBox QPushButton:default:hover {
                background-color: #229954;
            }

            QMessageBox QPushButton:default:pressed {
                background-color: #1e8449;
            }

            QMessageBox QLabel#qt_msgbox_label {
                color: #2c3e50;
                font-size: 14px;
            }

            QMessageBox QLabel#qt_msgboxex_icon_label {
                padding-right: 15px;
            }
        """)
        msg.exec()

    # Converts between currencies
    def convert(self):
        # Displays message if both from and to are the same
        if self.fromCurrency == self.toCurrency:
            self.show_error("Can't convert same currency")
            return

        amount = self.ui.amountInput.text()
        exchange_rate = self.get_latest_rate(self.fromCurrency)["conversion_rates"][self.toCurrency]
        result = float(exchange_rate) * float(amount)

        # Outputs the information on the UI
        self.ui.resultLabel.setText(f"{result:.2f} {self.toCurrency}")
        self.ui.exchangeRateLabel.setText(f"{exchange_rate}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
