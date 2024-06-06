import base64
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers import AutoModelForImageSegmentation
from torchvision.transforms.functional import normalize
import torch
import torch.nn.functional as F
import numpy as np
import requests
from PIL import Image
import io
import datetime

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

class BriaBackgroundRemoval():
    def __init__(self):
        # Load model
        self.model = AutoModelForImageSegmentation.from_pretrained("briaai/RMBG-1.4", trust_remote_code=True)
        self.device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        self.model.eval()  # Set model to evaluation mode
        
    # Function to preprocess the image
    def preprocess_image(self, im: np.ndarray, model_input_size: list) -> torch.Tensor:
        if len(im.shape) < 3:
            im = im[:, :, np.newaxis]
        if im.shape[2] == 1:  # if single channel, repeat to make it 3 channels
            im = np.repeat(im, 3, axis=2)
        im_tensor = torch.tensor(im, dtype=torch.float32).permute(2, 0, 1)
        im_tensor = F.interpolate(torch.unsqueeze(im_tensor, 0), size=model_input_size, mode='bilinear')
        image = torch.divide(im_tensor, 255.0)
        image = normalize(image, [0.5, 0.5, 0.5], [1.0, 1.0, 1.0])
        return image

    # Function to postprocess the image
    def postprocess_image(self, result: torch.Tensor, im_size: list) -> np.ndarray:
        result = torch.squeeze(F.interpolate(result, size=im_size, mode='bilinear'), 0)
        result = (result - result.min()) / (result.max() - result.min())
        im_array = (result * 255).permute(1, 2, 0).cpu().data.numpy().astype(np.uint8)
        im_array = np.squeeze(im_array)
        return im_array
    
    def remove_background(self, image_url):
        # Prepare input
        response = requests.get(image_url)
        orig_im = np.array(Image.open(io.BytesIO(response.content)))
        orig_im_size = orig_im.shape[0:2]

        # Increase input resolution for better detail
        high_res_size = [1024, 1024]

        # Number of refinement steps
        num_refinement_steps = 5

        # Initial preprocessing
        image = self.preprocess_image(orig_im, high_res_size).to(self.device)

        for step in range(num_refinement_steps):
            # Inference with full precision
            with torch.no_grad():
                result = self.model(image)

            # Post process
            result_image = self.postprocess_image(result[0][0], high_res_size)

            # Prepare for next iteration
            image = self.preprocess_image(result_image, high_res_size).to(self.device)

        # Final post process to original size
        result_image = self.postprocess_image(result[0][0], orig_im_size)

        # Save result
        pil_im = Image.fromarray(result_image)
        no_bg_image = Image.new("RGBA", pil_im.size, (0, 0, 0, 0))
        orig_image = Image.open(io.BytesIO(response.content))
        no_bg_image.paste(orig_image, mask=pil_im)

        # Generate a unique filename using the current date and time
        # current_time = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        # local_image_path = f"generated_image_{current_time}.png"

        # Save the image locally
        # no_bg_image.save(local_image_path)
        buffered = io.BytesIO()
        no_bg_image.save(buffered, format="PNG")
        image_base64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
        return image_base64