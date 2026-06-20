from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, RichLog
# from textual import on

from agent import Agent


class ResearchAgentUI(App):

    BINDINGS = [
        ("ctrl+l", "clear_display", "Clear Display"),
        ("ctrl+q", "quit", "Quit"),
    ]

    def __init__(self):
        super().__init__()
        self.agent = Agent()

    def compose(self) -> ComposeResult:

        yield Header()

        self.chat_log = RichLog(
            wrap=True,
            markup=True
        )
        yield self.chat_log

        self.input_box = Input(
            placeholder="Ask a research question..."
        )
        yield self.input_box

        yield Footer()

    def on_input_submitted(self, event: Input.Submitted):

        question = event.value.strip()

        if not question:
            return

        self.chat_log.write(
            f"[bold green]You:[/bold green] {question}"
        )

        self.input_box.value = ""

        self.get_response(question)

    def get_response(self, question):

        try:

            answer = self.agent.chat(question)

            self.chat_log.write(
                f"[bold cyan]Agent:[/bold cyan] {answer}"
)

        except Exception as e:

            self.chat_log.write(
                f"[bold red]Error:[/bold red] {e}"
)

    def action_clear_display(self):

        self.chat_log.clear()

    def action_quit(self):

        self.exit()


if __name__ == "__main__":
    ResearchAgentUI().run()