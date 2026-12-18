# Shims

A shim is a small adapter between the shape this generator assumes and the
shape your model actually has. There are two distinct kinds, and the word is
used for both, which is confusing until you see it written down:

1. **Parameter shims** — functions that convert one request or response value.
   Named in an endpoint's `shim` and `test_shim` fields.
2. **Model shims** — classes that wrap a model whose API does not fit. Named in
   `model_module` and `model_object`.

---

## The contract a model must satisfy

The generator assumes your model is **an object you construct once at start-up,
with a method you call per request**. It builds `self.model =
YourClass(your_args)` when the AIM starts, and calls `self.model.your_method(…)`
for each request.

### What the method returns depends on whether you set an output shim

🔴 **These two cases are opposite, and getting them the wrong way round is the
most likely way to break an AIM.**

**With no output shim** (`shim: text` on the endpoint's `output`), your method
should return **`(result, cost)`**. The cost is reported to the caller as the
ProcessingUnits used and is what a node bills on. Every shim in `shims/`
returns a pair, which is why they work this way round.

If it returns a bare value instead, the AIM still works and **reports a cost of
zero for every call** — rarely what you want.

**With an output shim** (`shim: shims.something`), your method should return
**the bare value**. The generated code hands your result straight to the shim,
and the shim is what produces the pair:

```python
response, cost = shims.text.text_and_cost(result)
```

So a method that returns `(result, cost)` *and* has an output shim hands the
shim a tuple, and every shipped output shim expects a bare value —
`text_and_cost` would fail calling `.split` on a tuple. Pick one or the other:
return a pair, or set an output shim.

---

## Parameter shims

Values arrive in a JSON request body, so binary data — images, audio — is
URL-safe base64 encoded. These functions get it into and out of that form.

Set `shim: text` when no conversion is needed.

| shim | takes | gives back |
|---|---|---|
| `text` | — | the value unchanged |
| `map.text` | a dict from the model | the value of its `text` key, with cost as a word count |
| `shims.text.text_and_cost` | a string | `(the string, word count)` |
| `shims.text.ocr_to_text` | a list of OCR triplets | `(the strings joined, how many)` |
| `shims.file.file_to_text` | a **filename** | the file's contents as text |
| `shims.file.file_to_base64` | a **filename** | the file base64-encoded |
| `shims.image.base64_to_jpg` | base64 | a temporary `.jpg` filename |
| `shims.audio.base64_to_wav` | base64 | a temporary `.wav` filename |
| `shims.audio.wav_to_base64` | a **filename** | the file base64-encoded |
| `shims.audio.torch_to_wav` | a torch audio tensor | `(wav as base64, duration × 4)` |

⚠️ **Note which of these take a filename rather than data.** The
`base64_to_*` functions write a temporary file and hand you its path, so a model
that wants a path gets one directly. The `*_to_base64` and `file_to_*`
functions go the other way and expect a path. Chaining is manual: there is one
shim per parameter, not a pipeline.

🔴 **`shims.file.base64_to_file` is offered by `init.py` but cannot be used as a
parameter shim.** It takes two arguments (`filename`, `data`) and the generated
code calls a parameter shim with one, so it raises `TypeError` on the first
request. Use `shims.image.base64_to_jpg` or `shims.audio.base64_to_wav`, which
make their own temporary file.

⚠️ `shims.audio.torch_to_wav` shells out to `soxi` to measure duration. The
generated Dockerfile installs `sox`, so this works in the container; it will
fail outside one if `sox` is not present.

### Shims not on the menu

`init.py` validates `shim` against a fixed list, but `generate.py` does not —
it accepts any dotted name starting with `shims.` and copies the matching
module in. So to use something of your own, write it into `config.yml` by hand.
`shims.audio.wav_to_torch` exists in the library but is not on the menu, for
example.

---

## Model shims

When a model is not an object-with-a-method, wrap it in one. `shims/OLS.py` is
the shortest example — statsmodels builds a new model per call, so the shim
presents a `predict` method instead:

```python
import statsmodels.api as sm

class OLS:
    def __init__(self):
        pass

    def predict(self, data):
        X = sm.add_constant(data['x'])
        results = sm.OLS(data['y'], X).fit()
        return {"intercept": results.params[0], "slope": results.params[1]}, len(data['x'])
```

Then `model_module: shims.OLS`, `model_object: OLS`, `model_object_args: ()`,
and the endpoint's `method: predict`.

The library also ships:

| module | class | for |
|---|---|---|
| `shims.transformers` | `AutoModel` | Hugging Face causal language models |
| `shims.diffusers` | `AutoPipeline` | text-to-image diffusion pipelines |
| `shims.pipeline` | `Pipeline` | anything behind `transformers.pipeline`, e.g. sentiment analysis |
| `shims.gptq` | `AutoGPTQ` | GPTQ-quantised models |
| `shims.OLS` | `OLS` | statsmodels OLS regression |

Each takes the model name as its constructor argument where it needs one — so
`model_object_args: ("sentiment-analysis")` for `Pipeline`.

### Where to put your own

**Put a model shim in this repository's `shims/` directory.** `generate.py`
copies `shims/<module>.py` into `projects/<name>/app/shims/`, so that is how a
shim reaches the container.

A class that lives only in a project's own copy still works, and `generate.py`
will not overwrite it — it compares the two and keeps the project's version,
saying so. But it is invisible to every other project, and nothing tests it.
Several committed examples are in that state. Prefer the shared directory.

### What the generator needs to know about a new shim

If your shim imports a third-party package, add it to `SHIM_REQUIREMENTS` in
`lib/requirements.py`, keyed by module name. That is what puts the dependency
into the generated `requirements.txt`. `generate.py` warns if it meets a shim
module it has no entry for, rather than silently generating an AIM that cannot
import.

Alternatively, list the packages under `extra_requirements` in the project's
`config.yml` — appropriate for a one-off, where the map is for a shim that will
be reused.
