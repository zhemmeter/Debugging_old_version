import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QGridLayout, QPushButton, QMessageBox, QTableWidget, QTableWidgetItem
from PyQt6.QtGui import QColor

from PyQt6.QtCore import Qt, QThreadPool

class MainWindow(QMainWindow):
    def __init__(self, connections=None):
        super().__init__()
        self.connections = connections
        self.setWindowTitle("Debugging App for ReHapticKnob")
        self.resize(760, 200)

        container = QWidget()
        self.setCentralWidget(container)
        layout = QGridLayout(container)

        #Button to close the Debugging App
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.close)

       
        
        #Status Interface (Table)
        self.emergencies = ["Soft Safety", "Hard Safety", "Emergency Stop"]
        self.check_table = QTableWidget(len(self.emergencies), 5)

        for row, text in enumerate(self.emergencies):
            #Initialize table with emergency types and Program status "Waiting"
            self.check_table.setItem(row, 0, QTableWidgetItem(text))
            self.check_table.setItem(row, 1, QTableWidgetItem("Waiting"))  # Default status

            # Placeholder for error code
            self.check_table.setItem(row, 2, QTableWidgetItem(" ")) #empty if no error, otherwise show error code

             #Button to show a message box for more Information --> Will be moved in finished application to table
            AddInfo_message_button = QPushButton("Additional Information")
            self.check_table.setCellWidget(row, 3, AddInfo_message_button)
            AddInfo_message_button.clicked.connect(lambda checked, r=row: self.update_error_message(r))

            Developer_message_button = QPushButton("Developer Information")
            self.check_table.setCellWidget(row, 4, Developer_message_button)
            # Connect the button's clicked signal to a lambda function that shows the message box
            Developer_message_button.clicked.connect(lambda checked, r=row: self.update_error_message_developer(r))


        self.check_table.setColumnWidth(0, 150)
        self.check_table.setColumnWidth(1, 100)
        self.check_table.setColumnWidth(2, 100)
        self.check_table.setColumnWidth(3, 180)
        self.check_table.setColumnWidth(4, 180)


        #user should not be able to edit the table, only the program should update the status
        self.check_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)  # Make table read-only


        layout.addWidget(close_button, 0, 0)
        layout.addWidget(self.check_table, 1, 0, 2, 2)  # Span 1 row and 2 columns

        self.threadpool = QThreadPool()
    
    def update_status(self, row_index, status_text, color_rgb=None):
        item = self.check_table.item(row_index, 1)
        if item:
            item.setText(status_text)
            if color_rgb:
                item.setBackground(QColor(*color_rgb))
            else:
                item.setBackground(QColor(255, 255, 255))  # Default to white if no color provided
    
    def update_error_code(self, row_index):
        item = self.check_table.item(row_index, 2)
        error = "ERROR#00" + str(row_index + 1)  # Example error code, replace with actual code as needed
        if item:
            item.setText(error)  # Example error code, replace with actual code as needed
    
    def update_error_message(self, row, error=None):
        # get the error name and status from the table
        error_name = self.check_table.item(row, 0).text()
        status = self.check_table.item(row, 1).text()
        
        if error == None:
            message = f"Failure: {error_name}\ncurrent status: {status}\n\nDetails: No addtional Information for this error."
        
        else:
            message = f"Failure: {error_name}\ncurrent status: {status}\n\nDetails: {error}"

        QMessageBox.information(self, "Information", message)

    def update_error_message_developer(self, row, error=None):
        # get the error name and status from the table
        error_name = self.check_table.item(row, 0).text()
        status = self.check_table.item(row, 1).text()
        
        if error == None:
            message = f"Failure: {error_name}\ncurrent status: {status}\n\nDetails: No developer Information for this error."
        
        else:
            message = f"Failure: {error_name}\ncurrent status: {status}\n\nDetails: {error}"

        QMessageBox.information(self, "Information", message)
    
    # Communication with worker thread to update the status and error message in the table

    def on_progress_update(self, data):
        """is called when the worker reports 'Running'."""
        row_index, status_text, color_rgb = data
        self.update_status(row_index, status_text, color_rgb)
        
    def on_result_update(self, data):
        """is called when the worker reports the final result."""
        row_index, status_text, color_rgb, error_msg = data
        self.update_status(row_index, status_text, color_rgb)
        if error_msg:
            self.update_error_message(row_index, error_msg)
        else:
            self.update_error_message(row_index, "")

    def on_error_update(self, data):
        """is called when the worker reports an error."""
        exctype, value, traceback_str = data
        print(f"Worker Error: {traceback_str}")
        QMessageBox.critical(self, "Worker Error", f"Ein kritischer Fehler ist im Hintergrundprozess aufgetreten:\n{traceback_str}")

    def start_safety_check(self, connections=None, worker_function=None):
        """starts the worker thread and connects the signals."""
        from GUI.threading_utils import Worker
        
        
        worker = Worker(worker_function, connections=connections)

        worker.kwargs['progress_signal'] = worker.signals.progress
        worker.kwargs['result_signal'] = worker.signals.result
        
        # HERE connection is made between the worker signals and the MainWindow slots (functions to update the GUI):
        # if worker.signals.progress.emit() is called -> it calls self.on_progress_update
        worker.signals.progress.connect(self.on_progress_update)
        worker.signals.result.connect(self.on_result_update)
        worker.signals.error.connect(self.on_error_update)
        
        self.threadpool.start(worker)
