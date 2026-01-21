from textual.widgets import TextArea

class InputWindow(TextArea):

    DEFAULT_CSS = """
        InputWindow {
            height: 5;
            layer: input;
            dock: bottom;
        }
    """
    def __init__(self, *args, **kawargs):
        super().__init__(*args, language="markdown", **kawargs)