import os
import json
import uuid
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from tools.web import web_search, web_fetch

from tools.files import (
    read_file,
    write_file,
    list_files,
    edit_file
)

from tools.papers import (
    paper_search,
    read_paper
)

load_dotenv()


class Agent:

    def __init__(self):

        self.client = OpenAI(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1"
        )

        self.sessions_dir = Path(".agent/sessions")
        self.sessions_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        self.session_id = str(uuid.uuid4())

        self.messages = []

        self.system_prompt = self.load_agents_md()

        self.tools = [

            {
                "type": "function",
                "function": {
                    "name": "web_search",
                    "description": "Search the web",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string"
                            }
                        },
                        "required": ["query"]
                    }
                }
            },

            {
                "type": "function",
                "function": {
                    "name": "web_fetch",
                    "description": "Read webpage content",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string"
                            }
                        },
                        "required": ["url"]
                    }
                }
            },

            {
                "type": "function",
                "function": {
                    "name": "paper_search",
                    "description": "Search academic papers",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string"
                            }
                        },
                        "required": ["query"]
                    }
                }
            },

            {
                "type": "function",
                "function": {
                    "name": "read_paper",
                    "description": "Read a paper using arxiv id",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "arxiv_id": {
                                "type": "string"
                            }
                        },
                        "required": ["arxiv_id"]
                    }
                }
            },

            {
                "type": "function",
                "function": {
                    "name": "read_file",
                    "description": "Read a file",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {
                                "type": "string"
                            }
                        },
                        "required": ["path"]
                    }
                }
            },

            {
                "type": "function",
                "function": {
                    "name": "write_file",
                    "description": "Write content to a file",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {
                                "type": "string"
                            },
                            "content": {
                                "type": "string"
                            }
                        },
                        "required": [
                            "path",
                            "content"
                        ]
                    }
                }
            },

            {
                "type": "function",
                "function": {
                    "name": "list_files",
                    "description": "List files in directory",
                    "parameters": {
                        "type": "object",
                        "properties": {}
                    }
                }
            },

            {
                "type": "function",
                "function": {
                    "name": "edit_file",
                    "description": "Edit an existing file",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {
                                "type": "string"
                            },
                            "operation": {
                                "type": "string"
                            },
                            "old_text": {
                                "type": "string"
                            },
                            "new_text": {
                                "type": "string"
                            }
                        },
                        "required": [
                            "path",
                            "operation"
                        ]
                    }
                }
            }

        ]

    def load_agents_md(self):
        
        try:

            with open(
                "AGENTS.md",
                "r"
            ) as f:

                return f.read()

        except Exception:

            return (
                "You are a research assistant."
            )
    def dispatch(self, tool_name, arguments):

        if tool_name == "web_search":

            return web_search(
                arguments["query"]
        )

        elif tool_name == "web_fetch":

            return web_fetch(
                arguments["url"]
        )

        elif tool_name == "paper_search":

            return paper_search(
                arguments["query"]
        )

        elif tool_name == "read_paper":

            return read_paper(
                arguments["arxiv_id"]
        )

        elif tool_name == "read_file":

            return read_file(
                arguments["path"]
        )

        elif tool_name == "write_file":

            return write_file(
                arguments["path"],
                arguments["content"]
        )

        elif tool_name == "list_files":

            return list_files()

        elif tool_name == "edit_file":

            return edit_file(
            arguments["path"],
            arguments["operation"],
            arguments.get(
                "old_text",
                ""
            ),
            arguments.get(
                "new_text",
                ""
            )
        )

        return {
        "error":
        f"Unknown tool: {tool_name}"
    }

    def save_session(self):

        session_file = (
            self.sessions_dir /
            f"{self.session_id}.json"
        )

        with open(
            session_file,
            "w"
        ) as f:

            json.dump(
                self.messages,
                f,
                indent=2
            )

    def load_session(
        self,
        session_id
    ):

        session_file = (
            self.sessions_dir /
            f"{session_id}.json"
        )

        if not session_file.exists():

            return False

        with open(
            session_file,
            "r"
        ) as f:

            self.messages = json.load(f)

        self.session_id = session_id

        return True

    def chat(self, user_message):

        self.messages.append(
            {
                "role": "user",
                "content": user_message
            }
        )

        MAX_ITERATIONS = 10

        for _ in range(MAX_ITERATIONS):

            response = self.client.chat.completions.create(
                model="openai/gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": self.system_prompt
                    }
                ] + self.messages,
                tools=self.tools
            )

            message = response.choices[0].message

            if message.tool_calls:

                self.messages.append(
                    {
                        "role": "assistant",
                        "content": "",
                        "tool_calls": [
                            {
                                "id": tc.id,
                                "type": "function",
                                "function": {
                                    "name": tc.function.name,
                                    "arguments": tc.function.arguments
                                }
                            }
                            for tc in message.tool_calls
                        ]
                    }
                )

                for tool_call in message.tool_calls:

                    tool_name = tool_call.function.name

                    arguments = json.loads(
                        tool_call.function.arguments
                    )

                    result = self.dispatch(
                        tool_name,
                        arguments
                    )

                    self.messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps(result)
                        }
                    )

                continue

            else:

                answer = message.content

                self.messages.append(
                    {
                        "role": "assistant",
                        "content": answer
                    }
                )

                self.save_session()

                return answer

class REPLAgent(Agent):

    def run(self):

        print(
            "\nResearch Desk"
        )

        print(
            "Type 'exit' to quit.\n"
        )

        while True:

            question = input(
                "\nYou: "
            )

            if (
                question.lower()
                == "exit"
            ):
                break

            answer = self.chat(
                question
            )

            print(
                "\nAgent:",
                answer
            )


def main():

    import sys

    agent = REPLAgent()

    if len(sys.argv) > 1:

        question = " ".join(
            sys.argv[1:]
        )

        answer = agent.chat(
            question
        )

        print(answer)

    else:

        agent.run()


if __name__ == "__main__":
    main()