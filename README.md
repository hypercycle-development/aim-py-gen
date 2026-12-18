---
title: AI Models
---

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

🔑 **A model method should return two things — `(result, cost)`.** The cost is
reported back to the caller as the ProcessingUnits used, and every shim in
`shims/` follows this. If your method returns a bare value instead, the AIM
still works but **reports a cost of zero for every call** — which is rarely
what you want on a network that bills in ProcessingUnits.
`shims.text.text_and_cost` puts a bare value into the right shape.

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

There are 25 of them, and they are not all the same kind of thing. Some are
current generator output, some were generated against an older template and
have been maintained by hand since, and some are AIMs that were written by hand
and never generated at all. **Read an example for how an AIM is shaped, not as a
statement of what `generate.py` produces today.**

🔴 **Do not re-run `generate.py` over an existing example expecting to get it
back.** Several keep a model class of their own in `shims/` — `StableDiffXl`,
`CodeQwen`, `YolosObjectDetection` and others — and generating copies this
repository's generic `shims/<module>.py` over it, so the model the project
imports stops existing. A few also have a `config.yml` with no `endpoints`,
which would generate an AIM that serves nothing. Generate into a new project
name instead.

`projects/dummy-aim` in particular is a sample of the config format only. It
asks for a package that does not exist and has no test script.

The cheapest complete example to run is `regression-aim`: a real model, no
weights to download, no GPU, and a test that asserts a known answer.

---

The `init.py` script creates a YAML file from user inputs. It uses any previous version of the YAML file as a cache. It uses validators to ensure that the input values are of the right form.

## Initialisation

The initialisation script starts a dialog to obtain parameters for the AI model. If the script is run again, the values will default to the previously entered values. The script takes a parameter that is the name of the application, it must end with `-aim`.

```bash
python3 init.py myapp-aim
```

The application parameters are:

* A description of the project.
* The port number for the web server. This is usually 4000.
* The model name is the name of the Python module to install from `requirements.txt`.
* A short name for the model.
* The name of the Python module to import.
* The name of the object to import from the module.
* The arguments to construct the model object.
* The documentation URL.

Endpoints (multiple endpoints are possible).

* URI (endpoint address)
* The HTTP method (GET or POST).
* Input parameters:
  * Name.
  * Shim (text or conversion function name).
  * Label (if required for passing, e.g., label=value).
  * Test value (used for testing), strings must be quoted.
  * Test shim (text or conversion function name).
* Output parameter (similar to input parameters).
* Model function to call.
* A flag to say if the endpoint is public.
* A description of the endpoint.

## Mapping Functions

Each AI Model has one or more API functions to perform functionality. These functions have parameters that are typically strings, file names, or Torch Tensors.

The AI Models are Docker containers containing the AI Model wrapped in a Uvicorn web server. The web requests have input parameters that are in a JSON object that can be text or binary files such as WAV sound files. The binary files are URL-safe base64 encoded.

The base64 encoded files need to be converted into the correct form for the API call. A Python shims package has been created that contains the mapping functions.

A shim can be any of:

* `text` if it requires no processing.
* `map.text` to extract the value of the text key from a map.
* `shims.file.file_to_text` reads a text file into a string.
* `shims.file.file_to_base64` converts a binary file to a base64 string.
* `shims.file.base64_to_file` converts a base64 string into a binary file.
* `shims.text.text_and_cost` converts text into itself plus a cost.
* `shims.text.ocr_to_text` converts an OCR (position, string, accuracy) triplet list to a string and a cost.
* `shims.audio.torch_to_wav` converts torch audio to a WAV file and a cost.

## Generate Application

Run the Python program to generate the application.

```bash
python3 generate.py myapp-aim
```

This generates the Python scripts to run the AIM. It also generates a test script.

## Build Docker image

There are several ways by which a Docker image can be built. There is a Python script that builds the image locally.

```bash
python3 build.py myapp-aim
```

There is a shell script that builds the image and pushes it to Docker Hub. The parameters are the project directory, the version number for the Docker image, and the name of the Docker Hub repository root.

```bash
./build.sh projects/myapp-aim 0.1.0 hypercycle
```

There is a GitHub action that performs a Docker build and push. Use a web browser to navigate to [Hypercycle aim-py-gen Actions](https://github.com/hypercycle-development/aim-py-gen/actions). Select the **AIM CI** workflow. Select *Run workflow*. Enter the project directory, the Docker tag required, and the name of the Docker Hub repository for the application. Hit *Run workflow*.

## Run the Application

```bash
docker run -d --name myapp -p 4000:4000 myapp
```

The AIMs can take several minutes to start up. Wait until the `docker logs` output ends with a `Uvicorn running` message.

## Test the Application

Run the automatically generated Python script.

```bash
PYTHONPATH=$PWD python3 projects/myapp-aim/test.py
```

## Transformers

Generative Pre-trained Transformer (GPT) AI models can be loaded and run through Python wrapper classes called `transformers`. There are also `diffusers` wrappers that are built on transformers. There are several different transformer classes. These work by passing the name of the QI model to the transformer constructor. The wrapper has a `generate` method to run the model. This may require that the input and output data be tokenized to and from tensors.

To facilitate running models that use transformers, wrapper classes have been written.

Large AI models require a lot of computation. This is particularly true of GPT models. A new approach is to use GPTQ quantisation. A wrapper class has been created to use `auto-gptq`.

## Example: Tortoise Text-to-Speech (TTS)

The function on the API requires two parameters, the text to convert, and a sample voice WAV file. The output is a WAV file of the text spoken in the sample voice.

The first stage of packaging is to run the initialisation script to describe the web wrapper around the model.

### Run Initialisation

```bash
python3 init.py tortoise-tts-aim
```

Follow the prompts to provide details about your project and the model.

```bash
Please enter a description for this project: Tortoise Text to Speech
Please enter a port number: 4000
Please enter the name of the model: tortoise-tts
Please enter a short name for the model: ttts
Model module to import: tortoise.api
Model object to import: TextToSpeech
Model object arguments: (kv_cache=True, half=True)
Please enter a URL for the model documentation: https://github.com/neonbjb/tortoise-tts
Do you want to describe another endpoint? y/n y
Endpoint name: Speak
URI: /speak
Input HTTP method: POST
Do you want to describe another input parameter? y/n y
Input parameter name: message
Input parameter shim: text
Input parameter label:
Input parameter test: "The quick brown fox jumped over the lazy dog"
Input parameter test shim: text
Do you want to describe another input parameter? y/n n
Output parameter name: speech
Output parameter shim: shims.audio.torch_to_wav
Output parameter label:
Output parameter test: "test/speech.wav"
Output parameter test shim: shims.file.base64_to_file
Model method: tts_with_preset
Is it public? y/n y
documentation: Convert text and a voice sample to the text spoken in the sample voice
Do you want to describe another endpoint? y/n n
```

This creates the file `projects/tortoise-tts-aim/config.yml`.

### Generate Application

Run the program to generate the application.

```bash
python3 generate.py tortoise-tts-aim
```

### Build Docker image

```bash
python3 build.py tortoise-tts-aim
```

### Run the AIM in a Docker Container

```bash
docker run -d --name tts -p 4000:4000 tortoise-tts-aim
docker logs tts
```

It takes several minutes to start up as it has to fetch the model. Wait until the `docker logs` output ends with a `Uvicorn running` message.

### Test the Application

```bash
PYTHONPATH=$PWD python3 projects/tortoise-tts-aim/test.py
```

## Example: Whisper Speech to Text

Whisper converts voice files into text.

The first stage of packaging is to run the initialisation script to describe the web wrapper around the model.

### Run Initialisation

```bash
python3 init.py whisper-aim
```

Follow the prompts to provide details about your project and the model.

```bash
Please enter a description for this project: Whisper Speech to Text
Please enter a port number: 4000
Please enter the name of the model: git+https://github.com/openai/whisper.git 
Please enter a short name for the model: wstt
Model module to import: whisper
Model object to import: load_model
Model object arguments: ("base")
Please enter a URL for the model documentation: https://github.com/openai/whisper
Do you want to describe another endpoint? y/n y
Endpoint name: Transcribe
URI: /transcribe
Input HTTP method: POST
Do you want to describe another input parameter? y/n y
Input parameter name: voice
Input parameter shim: shims.audio.base64_to_wav
Input parameter label:
Input parameter test: "test/speech.wav"
Input parameter test shim: shims.audio.wav_to_base64
Do you want to describe another input parameter? y/n n
Output parameter name: text
Output parameter type: map.text
Output parameter label:
Output parameter test:
Output parameter test shim: text
Model method: transcribe
Is it public? y/n y
documentation: Convert voice sound file to text
Do you want to describe another endpoint? y/n n
```

This creates the file `projects/whisper-aim/config.yml`.

### Generate Application

Run the program to generate the application.

```bash
python3 generate.py whisper-aim
```

### Build Docker image

```bash
python3 build.py whisper-aim
```

### Run the AIM in a Docker Container

```bash
docker run -d --name wstt -p 4000:4000 whisper-aim
docker logs wstt
```

It takes several minutes to start up as it has to fetch the model. Wait until the `docker logs` output ends with a `Uvicorn running` message.

### Test the Application

```bash
PYTHONPATH=$PWD python3 projects/whisper-aim/test.py
```

## Example: OCR Image to Text

Easy OCR converts image files into text in several languages.

The first stage of packaging is to run the initialisation script to describe the web wrapper around the model.

### Run Initialisation

```bash
python3 init.py ocr-aim
```

Follow the prompts to provide details about your project and the model.

```bash
Please enter a description for this project: OCR Image Text
Please enter a port number: 4000
Please enter the name of the model: easyocr
Please enter a short name for the model: ocr
Model module to import: easyocr
Model object to import: Reader
Model object arguments: (['en'])
Please enter a URL for the model documentation: https://pypi.org/project/easyocr
Do you want to describe another endpoint? y/n y
Endpoint name: OCR
URI: /ocr
Input HTTP method: POST
Do you want to describe another input parameter? y/n y
Input parameter name: image
Input parameter shim: shims.image.base64_to_jpg
Input parameter label:
Input parameter test: "test/test_image.jpg"
Input parameter test shim: shims.file_to_base64
Do you want to describe another input parameter? y/n n
Output parameter name: text
Output parameter shim: shims.text.ocr_to_text
Output parameter label:
Output parameter test:
Output parameter test shim: shims.base64_to_file
Model method: readtext
Is it public? y/n y
documentation: Convert image file to text
Do you want to describe another endpoint? y/n n
```

This creates the file `projects/ocr-aim/config.yml`.

### Generate Application

Run the program to generate the application.

```bash
python3 generate.py ocr-aim
```

### Build Docker image

```bash
python3 build.py ocr-aim
```

### Run the AIM in a Docker Container

```bash
docker run -d --name ocr -p 4000:4000 ocr-aim
docker logs tts
```

It takes several minutes to start up as it has to fetch the model. Wait until the `docker logs` output ends with a `Uvicorn running` message.

### Test the Application

```bash
PYTHONPATH=$PWD python3 projects/ocr-aim/test.py
```

## Example: Regression Model

The model performs Ordinary Least Squares regression on a set of x and y value pairs. It returns the intercept `m` and the slope `b` from `y' = mx + b`.

This model doesn't fit the AIM generation model. A wrapper module `shims.OLS` has been created to make this model work.

The first stage of packaging is to run the initialisation script to describe the web wrapper around the model.

### Run Initialisation

```bash
python3 init.py regression-aim
```

Follow the prompts to provide details about your project and the model.

```bash
Please enter a description for this project: OLS regression.
Please enter a port number: 4000
Please enter the name of the model: statsmodels
Please enter a short name for the model: ols
Model module to import: shims.OLS
Model object to import: OLS
Model object arguments: ()
Please enter a URL for the model documentation: https://www.statsmodels.org/stable/examples/notebooks/generated/ols.html
Do you want to describe another endpoint? y/n y
Endpoint name: Predict
URI: /predict
Input HTTP method: POST
Do you want to describe another input parameter? y/n y
Input parameter name: data
Input parameter shim: text
Input parameter label:
Input parameter test: {"x": [1, 2, 3, 4, 5], "y": [1, 2, 3, 4, 5]}
Input parameter test shim: text
Do you want to describe another input parameter? y/n n
Output parameter name: result
Output parameter shim: text
Output parameter label:
Output parameter test:
Output test shim: text
Model method: predict
Is it public? y/n y
documentation: Perform OLS regression on lists of x and y values and return the slope and intercept.
Do you want to describe another endpoint? y/n n
```

This creates the file `projects/regression-aim/config.yml`.

### Generate Application

Run the program to generate the application.

```bash
python3 generate.py regression-aim
```

### Build Docker image

```bash
python3 build.py regression-aim
```

### Run the AIM in a Docker Container

```bash
docker run -d --name reg -p 4000:4000 regression-aim
docker logs reg
```

It takes several minutes to start up as it has to fetch the model. Wait until the `docker logs` output ends with a `Uvicorn running` message.

### Test the Application

```bash
PYTHONPATH=$PWD python3 projects/regression-aim/test.py
```

## Example: Stable Diffusion Text to Image

The diffusers auto-pipeline supports several trained models, including the stable diffusion text to image model. This takes a text description of an object and returns an image of it.

This model doesn't fit the AIM generation model. A wrapper module `shims.diffusers` has been created to make this model work.

The first stage of packaging is to run the initialisation script to describe the web wrapper around the model.

### Run Initialisation

```bash
python3 init.py diffusers-aim
```

Follow the prompts to provide details about your project and the model.

```bash
Please enter a description for this project: Stable diffusers text to image.
Please enter a port number: 4000
Please enter the name of the model: diffusers
Please enter a short name for the model: sdiff
Model module to import: shims.diffusers
Model object to import: AutoPipeline
Model object arguments: ()
Please enter a URL for the model documentation: https://huggingface.co/docs/diffusers/en/api/pipelines/auto_pipeline
Do you want to describe another endpoint? y/n y
Endpoint name: Generate
URI: /generate
Input HTTP method: POST
Do you want to describe another input parameter? y/n y
Input parameter name: prompt
Input parameter shim: text
Input parameter label:
Input parameter test: "A monkey dancing in a club"
Input parameter test shim: text
Do you want to describe another input parameter? y/n n
Output parameter name: result
Output parameter shim: text
Output parameter label:
Output parameter test: "test/monkey.png"
Output parameter test shim: text
Output test shim: shims.file.base64_to_file
Model method: generate
Is it public? y/n y
documentation: Enter text describing an image and return an image.
Do you want to describe another endpoint? y/n n
```

This creates the file `projects/regression-aim/config.yml`.

### Generate Application

Run the program to generate the application.

```bash
python3 generate.py diffusers-aim
```

### Build Docker image

```bash
python3 build.py diffusers-aim
```

### Run the AIM in a Docker Container

```bash
docker run -d --name diff -p 4000:4000 diffusers-aim
docker logs diff
```

It takes several minutes to start up as it has to fetch the model. Wait until the `docker logs` output ends with a `Uvicorn running` message.

### Test the Application

```bash
PYTHONPATH=$PWD python3 projects/diffusers-aim/test.py
```

## Example: Llama Questions and Answers

The `llama-7b` AI model answers simple questions.

The first stage of packaging is to run the initialisation script to describe the web wrapper around the model.

### Run Initialisation

```bash
python3 init.py llama-aim
```

Follow the prompts to provide details about your project and the model.

```bash
Please enter a description for this project: Llama question and answer.
Please enter a port number: 4000
Please enter the name of the model: transformers
Please enter a short name for the model: llm
Model module to import: shims.transformers
Model object to import: AutoModel
Model object arguments: ("huggyllama/llama-7b")
Please enter a URL for the model documentation: https://huggingface.co/huggyllama/llama-7b
Do you want to describe another endpoint? y/n y
Endpoint name: Generate
URI: /generate
Input HTTP method: POST
Do you want to describe another input parameter? y/n y
Input parameter name: question
Input parameter shim: text
Input parameter label:
Input parameter test: "Who was the first president of the united states?"
Input parameter test shim: text
Do you want to describe another input parameter? y/n n
Output parameter name: result
Output parameter shim: text
Output parameter label:
Output parameter test:
Output parameter test shim: text
Output test shim: text
Model method: generate
Is it public? y/n y
documentation: Enter a question and get an answer.
Do you want to describe another endpoint? y/n n
```

This creates the file `projects/llama-aim/config.yml`.

### Generate Application

Run the program to generate the application.

```bash
python3 generate.py llama-aim
```

### Build Docker image

```bash
python3 build.py llama-aim
```

### Run the AIM in a Docker Container

```bash
docker run -d --name diff -p 4000:4000 llama-aim
docker logs diff
```

It takes several minutes to start up as it has to fetch the model. Wait until the `docker logs` output ends with a `Uvicorn running` message.

### Test the Application

```bash
PYTHONPATH=$PWD python3 projects/llama-aim/test.py
```

## Example: Orca Text Processing

The Orca AI model is available with GPTQ quantisation. The model is passed a prompt template that contains:

* System prompt: instructions to the model as to what to do.
* User: the text to process.
* Optional inputs.

A wrapper class has been written that takes the contents of two files. One contains the system prompt. This can specify keywords. The second file contains the text to process. The wrapper creates the prompt template and calls the model with it.

The first stage of packaging is to run the initialisation script to describe the web wrapper around the model.

### Run Initialisation

```bash
python3 init.py orca-aim
```

Follow the prompts to provide details about your project and the model.

```bash
Please enter a description for this project: Orca text processing.
Please enter a port number: 4000
Please enter the name of the model: auto-qptq
Please enter a short name for the model: orca
Model module to import: shims.gptq
Model object to import: AutoGPTQ
Model object arguments: ("TheBloke/OpenOrca_Preview1-200k-GPT4_LLaMA-13B-GPTQ", "model")
Please enter a URL for the model documentation: https://huggingface.co/TheBloke/orca_mini_13B-GPTQ
Do you want to describe another endpoint? y/n y
Endpoint name: Generate
URI: /generate
Input HTTP method: POST
Do you want to describe another input parameter? y/n y
Input parameter name: prompt
Input parameter shim: text
Input parameter label:
Input parameter test: test/prompt.txt
Input parameter test shim: shims.file.file_to_text
Do you want to describe another input parameter? y/n y
Input parameter name: text
Input parameter shim: text
Input parameter label:
Input parameter test: test/user.txt
Input parameter test shim: shims.file.file_to_text
Do you want to describe another input parameter? y/n n
Output parameter name: result
Output parameter shim: text
Output parameter label:
Output parameter test:
Output parameter test shim: text
Output test shim: text
Model method: generate
Is it public? y/n y
documentation: Enter a system prompt containing instructions and user text to process.
Do you want to describe another endpoint? y/n n
```

This creates the file `projects/orca-aim/config.yml`.

### Generate Application

Run the program to generate the application.

```bash
python3 generate.py orca-aim
```

### Build Docker image

```bash
python3 build.py orca-aim
```

### Run the AIM in a Docker Container

```bash
docker run -d --name diff -p 4000:4000 orca-aim
docker logs diff
```

It takes several minutes to start up as it has to fetch the model. Wait until the `docker logs` output ends with a `Uvicorn running` message.

### Test the Application

```bash
PYTHONPATH=$PWD python3 projects/orca-aim/test.py
```

### Run Time Problem

This application generates a runtime error:

```bash
ERROR:    Exception in ASGI application
...
RuntimeError: Unexpected floating ScalarType in at::autocast::prioritize
```

## Example: Sentiment Analyzer

The sentiment analyzer runs one of over 200 sentiment analysis AI models that are available. The input is a line of text. The output is whether the text is positive or negative and a score of the certainty of the result.

The first stage of packaging is to run the initialisation script to describe the web wrapper around the model.

### Run Initialisation

```bash
python3 init.py sentiment-aim
```

Follow the prompts to provide details about your project and the model.

```bash
Please enter a description for this project: Sentiment analyser.
Please enter a port number: 4000
Please enter the name of the model: transformers
Please enter a short name for the model: sa
Model module to import: shims.pipeline
Model object to import: Pipeline
Model object arguments: ("sentiment-analysis")
Please enter a URL for the model documentation: https://huggingface.co/blog/sentiment-analysis-python
Do you want to describe another endpoint? y/n y
Endpoint name: Predict
URI: /predict
Input HTTP method: POST
Do you want to describe another input parameter? y/n y
Input parameter name: message
Input parameter shim: text
Input parameter label:
Input parameter test: "I am very angry with yu!"
Input parameter test shim: text
Do you want to describe another input parameter? y/n n
Output parameter name: result
Output parameter shim: text
Output parameter label:
Output parameter test:
Output parameter test shim: text
Output test shim: text
Model method: generate
Is it public? y/n y
documentation: Enter text and get whether is is positive or negative.
Do you want to describe another endpoint? y/n n
```

This creates the file `projects/sentiment-aim/config.yml`.

### Generate Application

Run the program to generate the application.

```bash
python3 generate.py sentiment-aim
```

### Build Docker image

```bash
python3 build.py sentiment-aim
```

### Run the AIM in a Docker Container

```bash
docker run -d --name diff -p 4000:4000 sentiment-aim
docker logs diff
```

It takes several minutes to start up as it has to fetch the model. Wait until the `docker logs` output ends with a `Uvicorn running` message.

### Test the Application

```bash
PYTHONPATH=$PWD python3 projects/sentiment-aim/test.py
```

---

## Licence

aim-py-gen is free software, licensed under the **GNU Lesser General Public
License version 3**. The full texts are in `COPYING.LESSER` (LGPL v3) and
`COPYING` (GPL v3, which the LGPL extends).

The AIMs you generate with it are yours. The generated application installs
[`pyhypercycle-aim`](https://github.com/hypercycle-development/pyhypercycle-aim),
which is separately licensed under Apache 2.0.
