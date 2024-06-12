from diffusers import DiffusionPipeline
import datetime
import torch

def main():
    pipe = DiffusionPipeline.from_pretrained(
        "cagliostrolab/animagine-xl-3.1",
        torch_dtype=torch.float16,
        use_safetensors=True,
    )
    pipe.to('cuda')

    prompt = "two men, oiled up, Yamaguchi, tsukishima, Tadashi Yamaguchi , tsukishima kei, kiss, kiss in mouth, haikyuu, upper body, eyes closed, kissing each other, outdoors, night, firework, wearing a kimono, tsukishima is taller than Yamaguchi, blushing"

    negative_prompt = "nsfw, lowres, (bad), text, error, fewer, extra, missing, worst quality, jpeg artifacts, low quality, watermark, unfinished, displeasing, oldest, early, chromatic aberration, signature, extra digits, artistic error, username, scan, [abstract]"

    image = pipe(
        prompt,
        negative_prompt=negative_prompt,
        width=832,
        height=1216,
        guidance_scale=7,
        num_inference_steps=28
    ).images[0]

    local_path = f"asuka_test_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}.png"
    image.save(local_path)

if __name__ =='__main__':
    main()