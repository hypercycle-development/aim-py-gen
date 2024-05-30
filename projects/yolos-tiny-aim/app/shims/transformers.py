import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, YolosForObjectDetection, YolosImageProcessor
from PIL import Image
import requests

class AutoModel:
    def __init__(self, modelname):
        self.tokenizer = AutoTokenizer.from_pretrained(modelname, use_fast=True)
        self.model = AutoModelForCausalLM.from_pretrained(modelname,
                            use_safetensors=True, torch_dtype=torch.bfloat16, low_cpu_mem_usage=True)
        
    def generate(self, inputdata):
        request = self.tokenizer.encode(inputdata, return_tensors="pt")
        outputs = self.model.generate(request, max_length=200, num_return_sequences=1)
        result = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return result, len(' '.split(inputdata))



class YolosObjectDetection():
    def __init__(self):

        self.model = YolosForObjectDetection.from_pretrained('hustvl/yolos-tiny')
        self.image_processor = YolosImageProcessor.from_pretrained("hustvl/yolos-tiny")
    
    def object_recognition(self, image_url) -> list:
        image = Image.open(requests.get(image_url, stream=True).raw)

        inputs = self.image_processor(images=image, return_tensors="pt")
        outputs = self.model(**inputs)

        # logits = outputs.logits
        # bboxex = outputs.pred_boxes

        objects_recognized = []
        
        target_sizes = torch.tensor([image.size[::-1]])
        results = self.image_processor.post_process_object_detection(outputs, threshold=0.9, target_sizes=target_sizes)[0]
        for score, label, box in zip(results["scores"], results["labels"], results["boxes"]):
            box = [round(i, 2) for i in box.tolist()]
            item = self.model.config.id2label[label.item()]
            confidence = round(score.item(), 3)
            
            objects_recognized.append((score, label, box, item,  confidence))
            # print(
            #     f"Detected {item} with confidence "
            #     f"{confidence} at location {box}"
            # )

        return objects_recognized