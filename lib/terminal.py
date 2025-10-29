class Terminal:
    """
    A custom stream to redirect stdout and stderr to a QPlainTextEdit widget.
    """
    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, text):
        """
        Append text to the QPlainTextEdit widget.
        """
        # Ensure updates happen on the main thread
        if self.text_widget:
            
            try:
                self.text_widget.clear()
            except Exception as e:
                print(f"Error clearing terminal: {str(e)}")
            
            self.text_widget.appendPlainText(text)
            self.text_widget.verticalScrollBar().setValue(self.text_widget.verticalScrollBar().maximum())

    def flush(self):
        """
        Required for compatibility with sys.stdout/sys.stderr.
        """
        pass