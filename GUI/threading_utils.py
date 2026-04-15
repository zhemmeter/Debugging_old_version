import sys
import traceback
from PyQt6.QtCore import QRunnable, QObject, pyqtSignal, pyqtSlot

class WorkerSignals(QObject):
    """Container for signals emitted by the worker thread."""
    # Status: "Running", "Okay", "Triggered"
    # Data: (row_index, status_text, color_rgb_tuple)
    progress = pyqtSignal(tuple) 
    
    # Final Result: (row_index, status_text, color_rgb_tuple, error_message)
    result = pyqtSignal(tuple)
    
    # Error Exception
    error = pyqtSignal(tuple)

class Worker(QRunnable):
    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self.fn = fn #functionn to execute
        self.args = args #arguments for the function
        self.kwargs = kwargs #keyword arguments for the function
        self.signals = WorkerSignals() #signals to communicate with the main thread
        self.daemon = True #optional: make the thread a daemon thread so it will automatically close when the main program exits

    @pyqtSlot()

    def run(self):
        try:
            # worker calls the function and emits signals based on the function's progress and result
            self.fn(*self.args, **self.kwargs)
        except Exception as e:
            exctype, value = sys.exc_info()[:2]
            self.signals.error.emit((exctype, value, traceback.format_exc()))
        finally:
            pass