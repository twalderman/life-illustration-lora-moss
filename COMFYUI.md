# Use the Life LoRA in ComfyUI

<img src="samples/comfyui-cpr.png" width="420" alt="Nurse giving chest compressions to a manikin, made in ComfyUI">

*Made in ComfyUI with the workflow on this page.*

You need **ComfyUI 0.49.0 or newer**. This is the version that we tested. Version 0.41.3 does not support MOSS-Image. You do not need custom nodes.

---

## 1. Download the files

The model files are in [Comfy-Org/MOSS-Image](https://huggingface.co/Comfy-Org/MOSS-Image) on Hugging Face. Put each file in the folder shown, inside your ComfyUI folder.

| File | Size | Folder |
|---|---|---|
| [`moss_image_sft_bf16.safetensors`](https://huggingface.co/Comfy-Org/MOSS-Image/resolve/main/diffusion_models/moss_image_sft_bf16.safetensors) | 10.2 GB | `models/diffusion_models` |
| [`qwen3.5_9b_bf16.safetensors`](https://huggingface.co/Comfy-Org/MOSS-Image/resolve/main/text_encoders/qwen3.5_9b_bf16.safetensors) | 19.3 GB | `models/text_encoders` |
| [`flux2-vae.safetensors`](https://huggingface.co/Comfy-Org/MOSS-Image/resolve/main/vae/flux2-vae.safetensors) | 0.3 GB | `models/vae` |
| [`life_v1.2_moss.safetensors`](https://github.com/twalderman/life-illustration-lora-moss/releases/latest) | 74 MB | `models/loras` |

Use the **SFT** model, not the *base* model. The LoRA was trained on SFT.

**Less memory?** The same page has smaller versions of the model and the text encoder (`int8` and `w4a8`). We did not test the LoRA with them.

---

## 2. Open the workflow

1. Download [`life_moss_workflow.json`](comfyui/life_moss_workflow.json).
2. Start ComfyUI and drag the file into the window.
3. If a node has a red frame, a model file is missing or has another name. Choose your file in that node.
4. Change the text after the style words, and press **Run**.

---

## 3. Or build it yourself

| Node | Setting |
|---|---|
| Load Diffusion Model | `moss_image_sft_bf16.safetensors`, weight type `default` |
| LoraLoaderModelOnly | `life_v1.2_moss.safetensors`, strength **1.0** |
| Load CLIP | `qwen3.5_9b_bf16.safetensors`, type **`moss_image`** |
| CLIP Text Encode, two times | your prompt, and an empty negative prompt |
| Empty Flux 2 Latent | width and height, both a multiple of 16 |
| KSampler | **50 steps**, CFG **3**, sampler `euler`, scheduler `simple`, denoise 1 |
| Load VAE, then VAE Decode | `flux2-vae.safetensors` |

Connect the LoRA between the diffusion model and the KSampler. The LoRA does not change the text encoder, so you do not need the loader that has a CLIP connection.

---

## 4. Write the prompt

Always start with the style words:

```
life_illustration, flat vector illustration, no outlines, no gradients, flat tone steps, faceless figures, white background. A nurse stands and writes on a tablet, full body.
```

**JSON prompts** work too. Make the line with [`make_prompt.py`](PROMPT_GUIDE.md#2-json-prompts), paste it as the complete prompt without the style words in front, and set the picture to the same size as the draft.

**Do you use ComfyUI's own MOSS-Image template?** It has a step that rewrites your prompt, and that step is on by default. Switch it off, because it can change the style words or your JSON.

---

## Tips

- **Use 50 steps.** At 20 steps, one of our test pictures had pale extra people beside an object.
- **For a picture of only an object, use a JSON prompt.** It gave us a clean object with nothing beside it.
- **The same seed gives a different picture in another program.** Compare the style, not the exact picture.

---

## What we tested

| | |
|---|---|
| ComfyUI | 0.49.0, without custom nodes |
| Computer | Apple M3 Max, 128 GB |
| Time | about 5 minutes for 768 x 768, and 10 minutes for 1024 x 1024, with 50 steps |
| Prompts | plain and JSON |

Two notes:

- Our test used another copy of the text encoder (`fp16`), not the exact file in the table above.
- We did not test on Windows, on Linux or on an NVIDIA card.
