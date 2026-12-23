# Life Illustration LoRA v1.2 for MOSS-Image

![Pictures made with Life v1.2](header.png)

A LoRA for [MOSS-Image](https://github.com/OpenMOSS/MOSS-Image) that makes pictures in the **Life Illustration** style: flat vector art with faceless people, for medical and healthcare training materials.

This is the MOSS-Image version. The version for Z-Image-Turbo is in [life-illustration-lora](https://github.com/twalderman/life-illustration-lora).

---

## Quick start

1. Download `life_v1.2_moss.safetensors` from [Releases](https://github.com/twalderman/life-illustration-lora-moss/releases/latest).
2. Load the **[MOSS-Image SFT](https://huggingface.co/OpenMOSS-Team/MOSS-Image-SFT)** model and add this LoRA at scale **1.0**.
3. Start your prompt with the style words below, then describe the picture.
4. Render with **50 steps** and guidance **3**.

Do you use ComfyUI? See the **[ComfyUI instructions](COMFYUI.md)**. They include a ready workflow.

**Trigger word:** `life_illustration`

**Style words.** The LoRA was trained with all of them, so use the full line:

```
life_illustration, flat vector illustration, no outlines, no gradients, flat tone steps, faceless figures, white background.
```

---

## With and without the LoRA

Same prompt, same seed, 20 steps.

![The same two prompts without and with the LoRA](samples/with-and-without.png)

---

## Samples

Each prompt starts with the style words above. All use scale 1.0 and guidance 3.

| Picture | Prompt after the style words | Settings |
|---|---|---|
| <img src="samples/cpr.png" width="260" alt="Nurse giving chest compressions to a manikin"> | A nurse in blue scrubs kneels and gives chest compressions to a training manikin on the floor. The manikin is a plain grey plastic torso with a smooth head, without arms and legs. | 768 x 768, 50 steps, seed 201 |
| <img src="samples/teaching.png" width="260" alt="Instructor and three learners around a bed"> | An instructor holds a tablet and teaches three adult learners who stand around a hospital bed. A plain grey plastic training manikin lies in the bed under a blanket. | 768 x 768, 50 steps, seed 202 |
| <img src="samples/paramedics.png" width="260" alt="Two paramedics with a patient in a park"> | Two paramedics help an adult patient who lies on the grass in a park. One paramedic kneels and opens a defibrillator, the other stands and talks on the phone. | 768 x 768, 50 steps, seed 204 |
| <img src="samples/emergency-bag.png" width="260" alt="Open red emergency bag"> | An open red emergency bag with bandages, a mask and an oxygen bottle. | 768 x 768, 20 steps, seed 103 |
| <img src="samples/nurse.png" width="260" alt="Nurse writing on a tablet"> | A nurse stands and writes on a tablet, full body. | 512 x 512, 20 steps, seed 5 |

---

## Recommended settings

| Setting | Value |
|---|---|
| Base model | MOSS-Image SFT |
| LoRA scale | 1.0 |
| Steps | 50 (20 is good for a quick look, but clearly weaker) |
| Guidance | 3 |
| Size | tested at 512 x 512 and 768 x 768 |

### Prompting

There are two ways to write a prompt. The **[full prompt guide](PROMPT_GUIDE.md)** explains both.

**1. A plain sentence** after the style words:

```
life_illustration, flat vector illustration, no outlines, no gradients, flat tone steps, faceless figures, white background. A nurse stands and writes on a tablet, full body.
```

**2. A JSON layout**, when you want to decide where each person and object goes. Write a draft with one box for each:

```json
{
  "width": 832, "height": 1216,
  "bbox_coord_space": "abs", "bbox_format": "xyxy",
  "summary": {
    "canvas": "single",
    "caption": "A healthcare worker stands and writes on a tablet, full body, on a plain white background."
  },
  "items": [
    {
      "label": "character",
      "caption": "A woman with brown skin, black curly hair and glasses, teal scrubs, purple-blue gloves and white shoes, stands turned slightly to the left and holds a dark tablet in one hand.",
      "bbox": [230, 90, 610, 1140]
    }
  ]
}
```

Then let the script check it, add the style words and make the one-line prompt:

```bash
python3 prompting/make_prompt.py draft.json
```

Paste the line that it prints as your prompt, and set the picture to the same width and height as the draft. There are four ready drafts in [`prompting/examples`](prompting/examples).

### Tips for prompts

- **Describe the content, not the style.** The style words already do that. Words such as "photo", "3D" or "realistic" work against the LoRA.
- **Say what each person looks like:** skin tone, hair, clothes with colours, and pose. "A paramedic in a dark blue uniform with purple gloves" works better than "a paramedic".
- **Faces have no eyes, nose or mouth.** Show feeling with the body, not with a smile.
- **Keep the scene simple.** One to three people and a few objects work best.

---

## Compatibility

For the MOSS-Image SFT model. The weights use `diffusion_model.*` names in the `safetensors` format. Tested in **ComfyUI 0.49.0**: the LoRA loads without a converter and without custom nodes ([instructions](COMFYUI.md)). The sample pictures here were made on Apple silicon and come from plain prompts.

It does not work with Z-Image-Turbo, FLUX or other models.

---

## Training

| | |
|---|---|
| Base model | MOSS-Image SFT |
| Training pictures | 100, each with a written caption |
| Rank / alpha | 16 / 16 |
| Learning rate | 0.0001 |
| Epoch used | 12 of 16 (step 1,080 of 1,440) |
| Trained on | Apple M3 Max, 128 GB, with the ComfyBox trainer |

The training pictures are not part of this repository.

---

## Files

| File | Size | Where |
|---|---|---|
| `life_v1.2_moss.safetensors` | 74 MB | [Releases](https://github.com/twalderman/life-illustration-lora-moss/releases/latest) |
| `PROMPT_GUIDE.md` | | how to write plain and JSON prompts |
| `COMFYUI.md` | | how to use the LoRA in ComfyUI |
| `comfyui/life_moss_workflow.json` | | ready workflow for ComfyUI |
| `prompting/` | | script that makes the JSON prompt, and example drafts |
| `samples/` | | example pictures, all made with this LoRA except the marked comparison |

SHA-256 of the LoRA file:

```
e2f295cdce522b98e4d0e3b7e2ab3b99ac5abad911f04f6266c9093379c8fd0f
```

---

## Limits

- Best with one clear subject. In scenes with several people, details such as bed wheels, cables and hands can be wrong.
- **Not checked by a clinician.** A picture can show a wrong technique that looks convincing. Have an expert check every picture before you use it for teaching.
- MOSS-Image cannot make a transparent background.

---

## License

This LoRA is released for **personal and educational use**. The MOSS-Image SFT base model has its own license (Apache 2.0).

The style is based on Laerdal Medical's Life Illustration style. This LoRA is not an official Laerdal Medical product and is not endorsed by Laerdal Medical.

---

## Thanks

- [Laerdal Medical](https://laerdal.com) for the Life Illustration style
- [OpenMOSS](https://github.com/OpenMOSS/MOSS-Image) for MOSS-Image ([code and user guide](https://github.com/OpenMOSS/MOSS-Image), [models](https://huggingface.co/OpenMOSS-Team))
