from ui.custom_ui import CustomUiDreammachine

# Custom class to redirect stdout and stderr
class OutputRedirector:
    def __init__(self):
        self.text_widget = 1

    def write(self, text):
        self.text_widget.appendPlainText(text)  # Append the text to the widget

    def flush(self):
        pass  # Required for file-like objects, but we don't need to implement anything here