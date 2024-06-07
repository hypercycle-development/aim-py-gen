import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, Automodel

from typing import Dict
import numpy as np
from transformers import AutoModel, AutoTokenizer
from sentence_transformers.util import cos_sim

class MixedBreadAi:
    def __init__(self):
        self.model_id = 'mixedbread-ai/mxbai-embed-large-v1'
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_id)
        self.model = AutoModel.from_pretrained(self.model_id).cuda()
    # For retrieval you need to pass this prompt. Please find our more in our blog post.
    def transform_query(self, query: str) -> str:
        """ For retrieval, add the prompt for query (not for documents).
        """
        return f'Represent this sentence for searching relevant passages: {query}'
    # The model works really well with cls pooling (default) but also with mean pooling.
    def pooling(self, outputs: torch.Tensor, inputs: Dict,  strategy: str = 'cls') -> np.ndarray:
        if strategy == 'cls':
            outputs = outputs[:, 0]
        elif strategy == 'mean':
            outputs = torch.sum(
                outputs * inputs["attention_mask"][:, :, None], dim=1) / torch.sum(inputs["attention_mask"])
        else:
            raise NotImplementedError
        return outputs.detach().cpu().numpy()
    
    def encode(self, docs):
        inputs = self.tokenizer(docs, padding=True, return_tensors='pt')
        for k, v in inputs.items():
            inputs[k] = v.cuda()
        outputs = self.model(**inputs).last_hidden_state
        embeddings = self.pooling(outputs, inputs, 'cls')

        similarities = cos_sim(embeddings[0], embeddings[1:])
        return similarities.tolist()