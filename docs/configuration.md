# `config.yml` reference

`init.py` writes this file by asking you questions; `generate.py` reads it and
writes nothing back. You can edit it by hand, and for five keys you have to —
`init.py` does not ask about them.

Re-running `init.py` on an existing project offers each previous answer as the
default, so it is a safe way to change one thing.

---

## Project keys

| key | what it is |
|---|---|
| `project_name` | The project directory under `projects/`, and the Docker image name. **Must end in `-aim`.** |
| `project_name_camelcase` | Derived from `project_name`; becomes the Python class name. **Do not edit** — `init.py` recomputes it. |
| `project_description` | One line. Becomes the Dockerfile's `description` label. |
| `project_port` | The port uvicorn listens on, and the one the Dockerfile exposes. Default `4000`; must be above 0 and below 64000. Overridable at run time with the `PORT` environment variable. |
| `doc_url` | A URL documenting the model. Appears in the AIM's manifest as `documentation_url`. Must look like a URL. |
| `license` | The licence **your AIM** is offered under, published in its manifest. Defaults to `unspecified`, which claims nothing rather than something untrue. An SPDX identifier such as `MIT` or `Apache-2.0` is the useful thing to put here. |

## Model keys

These four decide how the generated application gets hold of your model. The
generated code is `from <model_module> import <model_object>`, then
`self.model = <model_object><model_object_args>`.

| key | what it is |
|---|---|
| `model_name` | **The pip package to install.** This goes into `requirements.txt` verbatim. `init.py` calls it "the name of the model", which is misleading — it is a package name, like `statsmodels` or `transformers`. |
| `short_model_name` | A short label. Appears in the AIM's manifest as `short_name`. |
| `model_module` | The Python module to import from — either your model's own (`transformers`) or a shim (`shims.OLS`). |
| `model_object` | The class to import from it. |
| `model_object_args` | The constructor arguments, **as literal Python source**, pasted straight into the call. `()` for none; `("sentiment-analysis")` to pass one string. Mind the quoting: this is not escaped. |

## Endpoints

`endpoints` is a list. Each entry becomes one method on the generated class.

| key | what it is |
|---|---|
| `name` | Becomes the Python method name, so it must be a valid identifier. |
| `uri` | The path, e.g. `/predict`. |
| `input_method` | `POST` or `GET`. **Parameters arrive in a JSON body, so anything taking input must be `POST`** — no query string is read. |
| `method` | The method to call on your model object. |
| `is_public` | Whether the endpoint is free to call. |
| `documentation` | A sentence describing the endpoint. Appears in the endpoint manifest. |
| `request_parameters` | A list of input parameters — see below. May be empty. |
| `output` | A single output parameter, same shape. |

### Parameters

Both `request_parameters` entries and `output` take the same five keys.

| key | what it is |
|---|---|
| `name` | For an input, the JSON body key it is read from. For the output, the JSON key the result is returned under. |
| `shim` | How to convert it — see [Shims](shims.md). `text` means no conversion. |
| `label` | If set, the argument is passed to the model method by keyword (`label=value`) rather than positionally. Leave empty for positional. |
| `test` | The value the generated `test.py` sends. **Written as Python source** — a string needs its own quotes, as in `'"I am very angry with you!"'`. |
| `test_shim` | How the test script converts that value before sending. |

`init.py` only accepts a shim from a fixed list:

```
text                          map.text
shims.text.text_and_cost      shims.text.ocr_to_text
shims.file.file_to_text       shims.file.file_to_base64
shims.image.base64_to_jpg     shims.audio.base64_to_wav
shims.audio.wav_to_base64     shims.audio.torch_to_wav
```

⚠️ An endpoint's **output** `test_shim` is the one exception. The generated
test calls it with two arguments — the expected value and the response — so it
also accepts `shims.file.base64_to_file`, and only shims taking two arguments
are valid there.

Editing the file by hand bypasses that check, which is how you use a shim of
your own.

## Keys `init.py` does not ask about

Five more, added by hand when you need them.

| key | what it is |
|---|---|
| `terms_of_service` | A URL for your terms, published in the manifest. Defaults to empty. |
| `version` | The AIM's version, published in the manifest. Defaults to `0.1`. |
| `extra_requirements` | A list of extra pip packages. Use it when your model needs something the shims do not import — the generator works out the rest and cannot know about this. |
| `gpus` | Sets the image's `GPUS` label. Only needed if your model wants a GPU without going through a torch-based shim; otherwise the label is omitted and a node reads that as needing none. |
| `gpu_memory` | Sets `GPU_MEMORY`, e.g. `8GB`. Only read when `gpus` is set or torch is installed. |

---

## A complete example

`projects/regression-aim/config.yml`, which wraps statsmodels' OLS:

```yaml
doc_url: https://www.statsmodels.org/stable/examples/notebooks/generated/ols.html
endpoints:
- documentation: Perform OLS regression on lists of x and y values and return the
    slope and intercept.
  input_method: POST
  is_public: y
  method: predict
  name: Predict
  output:
    label: ''
    name: result
    shim: text
    test: ''
    test_shim: text
  request_parameters:
  - label: ''
    name: data
    shim: text
    test: '{"x": [1, 2, 3, 4, 5], "y": [1, 2, 3, 4, 5]}'
    test_shim: text
  uri: /predict
model_module: shims.OLS
model_name: statsmodels
model_object: OLS
model_object_args: ()
project_description: OLS regression.
project_name: regression-aim
project_name_camelcase: RegressionAim
project_port: '4000'
short_model_name: ols
```

That generates an AIM serving `POST /predict`, reading `data` from the JSON
body, calling `OLS().predict(data)`, and returning the result under `result`.
