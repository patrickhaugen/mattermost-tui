### Currently unused


# from textual.widget import Widget
# from textual.app import ComposeResult
# from textual.containers import Vertical
# from textual.widgets import Button

# class Team(Button):
#     # TODO: Add functionality for highlighting
#     DEFAULT_CSS = """
#     Team {
#         min-width: 6;
#         margin: 1;
#     }
#     """
#     def __init__(self, name: str):
#         char = name[0].upper()
#         super().__init__(char)

# class TeamList(Widget):
#     DEFAULT_CSS = """
#     TeamList {
#         width: 10;
#         dock: left;
#         border: solid blue;
#     }
#     """

#     team_list = ['Team 1', 'Team 2', ]

#     def compose(self) -> ComposeResult: -> ComposeResult:
#         with Vertical():
#             for t in self.team_list:
#                 yield Team(t)
