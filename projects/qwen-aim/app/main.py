import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.transformers import ChatModel
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "9002"))

messages = {
    "messages": {
        "last": "Hi",
        "history": ["Hello", "How are you?"],
    }
}

class QwenAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = ChatModel("Qwen/Qwen-7B-Chat")
        self.manifest = json.loads('{"name": "ChatModel", "short_name": "llm", "version": "0.1", "documentation_url": "https://huggingface.co/huggyllama/llama-7b", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    @aim_uri(
        uri="/chat",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": "Enter a question and get an answer.",
            "example_calls": [
                {
                    "method": "POST",
                    "body": {
                        "messages": messages,
                    },
                    "output":
                        {
                            "response": "Hello! How can I help you today? Is there something on your mind that you would like to talk about or ask me? I am here to listen and assist with any questions you may have.",
                            "history": "[\"hi\", \"Hello! How can I help you today? Is there something on your mind that you would like to talk about or ask me? I am here to listen and assist with any questions you may have.\"]"
                        }
                }
            ],
        },
    )
    async def Chat(self, request):
        body = await request.json()
        question = body["messages"]
        # costs = [
        #     {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0.1}
        # ]
        costs = [
          {
            "currency": "HyPC",
            "min": 0,
            "max": 1100000,
            "estimated_cost": 200000
          },
          {
            "currency": "ProcessingUnits",
            "min": 1,
            "max": 10,
            "estimated_cost": 2
          }
        ]
      
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        response, history, cost = self.model.chat(question)
        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost

        history = json.dumps(list(history[0]))
        print(response, history)
        return JSONResponseCORS(
             {"response": response, "history": history}, None , costs
        )
    

def main():
    app = QwenAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()