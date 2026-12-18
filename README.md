# aim-py-gen

Turns a trained AI model into a HyperCycle AIM — a Docker container that serves
the model behind a small HTTP API, ready for a HyperCycle node to install and
call.

You answer some questions about the model; it writes the web wrapper, the
Dockerfile, the dependency list and a test script. Four commands take you from
nothing to a running container:

```bash
python3 init.py myapp-aim       # ask about the model, write config.yml
python3 generate.py myapp-aim   # write the application from that config
python3 build.py myapp-aim      # build the Docker image
docker run -d --name myapp -p 4000:4000 myapp-aim
```

Every trained model has a different Python API, and that is the problem this
solves. The generator assumes one shape — an object you construct once and a
method you call per request — and *shims* adapt models that do not fit it.

## What it supports, and what it does not

**It assumes your model looks like this**: a class you instantiate with fixed
arguments at start-up, with a method that takes the request's parameters and
returns a result. If yours does, no code is needed. If it does not, write a
small shim class, as `shims/OLS.py` does for statsmodels.

🔑 **What your method should return depends on one setting, and the two cases
are opposite.** With no output shim, return `(result, cost)` — the cost is
reported to the caller as the ProcessingUnits used, and a bare value means a
cost of zero on every call. With an output shim set, return the bare value and
let the shim produce the pair. Getting this the wrong way round is the most
likely way to break an AIM; [`docs/shims.md`](docs/shims.md) spells it out.

**Supported:**

- Text in, text out. Binary in or out, URL-safe base64 encoded — images, WAV
  audio — via the file shims.
- Several endpoints per AIM, each with its own parameters and documentation.
  **Parameters arrive in a JSON request body, so an endpoint that takes any
  input must be `POST`.** `GET` works for an endpoint that takes none; query
  strings are not read.
- Hugging Face `transformers` and `diffusers` models through the wrapper
  classes in `shims/`, including GPTQ-quantised ones.
- Local builds, builds pushed to Docker Hub, and a GitHub Actions workflow.
- **Only the dependencies the project needs.** The generated
  `requirements.txt` is your model's package, `starlette`, and whatever the
  shims you use import. A CPU-only model gets no `torch`, and its image
  declares no GPU requirement — a node reads the absent label as needing none.
  The OLS regression example comes to 2.25 GB and builds in about a minute; it
  was 11.9 GB and twenty minutes when every project got the same ML stack.
  `extra_requirements`, `gpus` and `gpu_memory` in `config.yml` override.

**Not supported, or not done for you:**

- **Working out dependencies your model needs but your shims do not.** The
  generated `requirements.txt` holds your model's package, what the web wrapper
  needs, and what the shims you use import — nothing else. If your model needs
  something beyond that, list it under `extra_requirements` in `config.yml`.
- **Streaming responses.** Each endpoint reads the whole request body and
  returns one JSON response.
- **Authentication and payment.** The generated endpoints report costs and
  honour the `cost_only` header, but they set no price. What a node charges is
  the node's configuration, not this tool's.
- **Model downloads.** Models that fetch weights at start-up do so on first run,
  inside the container. Nothing is cached in the image.

## Install

```bash
pip install -r requirements.txt
```

That list exists for the **generated test scripts**, which import the whole
shim package and so need `torch`, `torchaudio` and `scipy` on your machine. If
you only want to generate and build, `pyyaml`, `jinja2` and `prompt_toolkit`
are enough.

## About the examples in `projects/`

🔑 **Start with [`projects/regression-aim`](projects/regression-aim). It is the
one example regenerated against the current version**, and it has been taken
end to end — it builds in about a minute, serves, and returns the right fit for
`y = x`. A real model (statsmodels OLS), no weights to download, no GPU.

⚠️ Note what its generated `test.py` actually checks: that the endpoint
answers `200` with a `result` key. It **prints** the value rather than
asserting it, because the generated test only compares a value when the
endpoint's output has a test shim, and this one does not. That is true of every
generated test, so read one as a smoke test rather than a correctness check.

⚠️ **The other 24 are output from a previous version of the generator and have
not been regenerated.** They are being brought up to date in January. Until then
they show how an AIM is *shaped*, not what `generate.py` produces today — the
differences are real and visible: their manifests claim a licence the generator
no longer writes, their Dockerfiles declare a GPU requirement it no longer
emits, and their `requirements.txt` carries a fixed machine-learning stack it no
longer uses. A few were written by hand and never generated at all.

🔴 **Do not re-run `generate.py` over one of those 24 expecting to get it back.**
It will keep a model class the project holds of its own — `StableDiffXl`,
`CodeQwen`, `YolosObjectDetection` and others live only in their project — and
tell you it has. But it still rewrites `app/main.py`, and several have
hand-written endpoint manifests, typed request bodies and error handling that no
template produces, so you would lose those. A few also have a `config.yml` with
no `endpoints` at all, which would generate an AIM that serves nothing.

**Generate into a new project name instead**, and read `regression-aim` when you
want to see what the current generator writes.

`projects/dummy-aim` is a sample of the config format only. It asks for a
package that does not exist, has no test script, and the generator refuses it.

---

## Using it

### 1. Describe the model

```bash
python3 init.py myapp-aim
```

A dialog asks about the project, the model and each endpoint, and writes
`projects/myapp-aim/config.yml`. Run it again on an existing project and every
previous answer comes back as the default, so changing one thing is cheap.

**Every question, and what it means, is in [`docs/configuration.md`](docs/configuration.md).**
Two worth knowing before you start: *the name of the model* is the **pip
package** to install, and *model object arguments* is **literal Python source**
pasted into the constructor call.

### 2. Generate

```bash
python3 generate.py myapp-aim
```

Writes `app/main.py`, `Dockerfile`, `requirements.txt` and `test.py` into the
project, and copies in the shims it uses. It reads `config.yml` and never
writes back to it.

### 3. Build

```bash
python3 build.py myapp-aim                       # locally
./build.sh projects/myapp-aim 0.1.0 hypercycle   # and push to Docker Hub
```

There is also a GitHub Action — the **AIM CI** workflow under
[Actions](https://github.com/hypercycle-development/aim-py-gen/actions) — which
takes the project directory, the tag, and the Docker Hub repository root.

### 4. Run and test

```bash
docker run -d --name myapp -p 4000:4000 myapp-aim
docker logs myapp
```

Startup can take minutes if the model fetches weights. Wait for
`Uvicorn running`. Then:

```bash
PYTHONPATH=$PWD python3 projects/myapp-aim/test.py
```

## Tests

```bash
python3 test_generator.py
```

Twenty-four tests. They run the real `generate.py` against a throwaway copy of the
repository, so your `projects/` tree is untouched, and they need only `pyyaml`
and `jinja2` — no model is downloaded and nothing needs a GPU. The main one
walks the generated code's syntax tree and reports any name a function uses but
never sets, which is the shape most generator faults take: code that imports
and starts, then dies on the first request.

## Documentation

| | |
|---|---|
| [`docs/configuration.md`](docs/configuration.md) | Every `config.yml` key, including the five `init.py` does not ask about |
| [`docs/shims.md`](docs/shims.md) | The model contract, the parameter-shim catalogue, and how to write your own |
| [`docs/examples.md`](docs/examples.md) | Eight models taken end to end |


---

## Licence

aim-py-gen is free software, licensed under the **GNU Lesser General Public
License version 3**. The full texts are in `COPYING.LESSER` (LGPL v3) and
`COPYING` (GPL v3, which the LGPL extends).

The AIMs you generate with it are yours. The generated application installs
[`pyhypercycle-aim`](https://github.com/hypercycle-development/pyhypercycle-aim),
which is separately licensed under Apache 2.0.
