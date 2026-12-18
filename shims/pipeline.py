import json
from transformers import pipeline

class Pipeline:
    def __init__(self, modelname):
        self.model = pipeline(modelname)

    def generate(self, message):
        result =  self.model(message)
        return json.dumps(result), len(message.split(' '))
