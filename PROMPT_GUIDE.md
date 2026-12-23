# Prompt guide

MOSS-Image takes two kinds of prompt with this LoRA:

| | Use it when | Example |
|---|---|---|
| **Plain sentence** | one person or object, or the exact position is not important | [below](#1-plain-prompts) |
| **JSON layout** | you want to decide who stands where, or you have several people, steps or words in the picture | [below](#2-json-prompts) |

---

## 1. Plain prompts

Start with the style words, then describe the picture in one to three sentences:

```
life_illustration, flat vector illustration, no outlines, no gradients, flat tone steps, faceless figures, white background. A nurse stands and writes on a tablet, full body.
```

The style words are the ones that the LoRA was trained with. Do not change them.

---

## 2. JSON prompts

A JSON prompt has a **summary** of the whole picture and one **box** for each person, object or piece of text.

You write a simple draft with normal pixel positions. The script `prompting/make_prompt.py` checks it, adds the style words and makes the one-line prompt for MOSS-Image. It needs Python 3 and nothing else.

### Step 1: write a draft

Save this as `draft.json`:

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

### Step 2: run the script

```bash
python3 prompting/make_prompt.py draft.json
```

It prints the finished prompt on one line:

```json
{"summary":{"meta":["life_illustration","flat vector illustration","no outlines","no gradients","flat tone steps","faceless figures","white background"],"canvas":"single","caption":"A healthcare worker stands and writes on a tablet, full body, on a plain white background."},"items":[{"label":"character","caption":"A woman with brown skin, black curly hair and glasses, teal scrubs, purple-blue gloves and white shoes, stands turned slightly to the left and holds a dark tablet in one hand.","bbox":[-518,-186,532,194]}],"bbox_coord_space":"abs_centralized","bbox_format":"yxyx"}
```

It also shows errors that you must correct, and warnings, for example when a word works against the style.

### Step 3: render

1. Paste the complete line as the prompt.
2. Set the picture to **exactly the width and height of the draft** (here 832 x 1216). The boxes are made for that size.
3. Add the LoRA at scale **1.0**, with 50 steps and guidance 3.

### Result

The draft [`equipment.json`](prompting/examples/equipment.json) gave this picture, at 1024 x 1024 with 50 steps and seed 201:

<img src="samples/json-stretcher.png" width="420" alt="Ambulance stretcher with an orange mattress, side view">

### The fields

| Field | Meaning |
|---|---|
| `width`, `height` | size of the picture in pixels, both a multiple of 16 |
| `bbox_coord_space`, `bbox_format` | always `"abs"` and `"xyxy"` in a draft |
| `summary.caption` | the whole picture in one sentence |
| `summary.canvas` | `single` for one picture, `multi_panel` for steps side by side, `collage` for a loose set |
| `summary.palette` | optional: four to six colours as hex values |
| `items[].label` | `character` for a person or animal, `object` for a thing, `text` for words in the picture |
| `items[].caption` | what is in this box |
| `items[].bbox` | the box: `[left, top, right, bottom]`, measured from the top left corner |
| `items[].text` | only for `text`: the exact words |
| `items[].tags`, `items[].palette` | optional |

Do not write the style words in a draft. The script adds them.

### Why a script?

MOSS-Image measures boxes from the **centre** of the picture, with top before left. The draft uses normal positions from the top left corner. To convert by hand:

1. `cx = width / 2` and `cy = height / 2`.
2. Each box `[left, top, right, bottom]` becomes `[top - cy, left - cx, bottom - cy, right - cx]`.
   Example on 832 x 1216: `[230, 90, 610, 1140]` becomes `[-518, -186, 532, 194]`.
3. Remove `width` and `height`. Set `bbox_coord_space` to `"abs_centralized"` and `bbox_format` to `"yxyx"`.
4. Put the seven style words in `summary.meta` as a list, first in the summary.

### Ready drafts

| Draft | Shows |
|---|---|
| [`one-person.json`](prompting/examples/one-person.json) | one standing person, tall |
| [`equipment.json`](prompting/examples/equipment.json) | one object, square |
| [`cpr-scene.json`](prompting/examples/cpr-scene.json) | three people and an object that overlap, wide |
| [`three-steps.json`](prompting/examples/three-steps.json) | three steps side by side |

---

## 3. Picture sizes

These are all about one megapixel, the size that MOSS-Image handles best.

| Use | Width x height |
|---|---|
| Square, one person or object | 1024 x 1024 |
| Slide or banner | 1344 x 768 |
| Wide card | 1472 x 640 |
| Document picture | 1152 x 864 |
| Standing person, poster | 832 x 1216 |
| Phone | 768 x 1344 |

---

## 4. How to write a good description

- **Describe the content, not the style.** Words such as "vector", "photo", "3D", "shading" or "minimal" work against the LoRA.
- **Describe each person:** skin tone, hair, clothes with colours, pose, and the direction they face. The model does not know what a name or a job looks like. Write "a paramedic in a dark blue uniform with purple gloves".
- **No faces.** Life figures have no eyes, nose or mouth, so "smiling" breaks the style. Use the body: a hand on a shoulder, a lowered head, raised arms.
- **Keep it simple:** a white background, one to three people, and up to about six items.
- **Say what overlaps:** "stands behind the bed", "holds the baby against her chest". The JSON has no setting for depth.
- **Be clear about left and right:** "on the left of the picture", "faces right".

### Box sizes that look right

| Figure | Box height / width | Height, compared with a standing adult |
|---|---|---|
| Standing | 2.5 (arms out: 1.8) | 1.0 |
| Walking | 1.8 | 1.0 |
| Bending forward | 1.4 | 0.75 |
| Sitting on a chair | 1.5 | 0.75 |
| Kneeling | 1.15 | 0.65 |
| In a wheelchair | 1.0 | 0.8 |
| Lying flat | 0.17 | 0.2 |

- Put feet, wheels and table legs on about the same line at the bottom, so that nothing floats.
- People and furniture that touch have boxes that overlap.
- Leave white space at the edges.

### Several steps in one picture

Use a wide picture and `"canvas": "multi_panel"`. Make one `character` box for each step, with the patient and the equipment in it, and leave about 40 pixels between the boxes. Describe the same person with the same words in every step. For four steps or more, make separate pictures.

### Words in the picture

It is usually better to add words later, in your slide or document. If you want them in the picture, use a `text` item:

```json
{"label": "text", "caption": "Large dark blue letters, centred", "text": "Call for help", "bbox": [400, 40, 944, 130]}
```

---

## 5. If the result is not good

| Problem | Try |
|---|---|
| The style is too weak | check that all style words are there, and use 50 steps |
| Poses look stiff or wrong | lower the LoRA scale to 0.8 or 0.6 |
| Things are in the wrong place | use a JSON prompt, and check that the picture size is the same as in the draft |
| Faces show features | remove words about faces and feelings |

**Medical accuracy:** describe the correct technique ("arms straight, both hands on the centre of the chest"), and have a clinical expert check every picture before you use it for teaching. Do not put real patient names in a prompt.
