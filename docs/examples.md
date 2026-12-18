# Worked examples

Eight models, taken end to end — the questions `init.py` was answered with, the
commands, and the test. They are the best guide to what answers look like for a
real model.

🔑 **Start with [the regression model](#example-regression-model).** Its
committed project is the only one regenerated against the current version of
the generator, and it has been taken end to end — a real model, no weights to
download, no GPU, about a minute to build, and it returns the right fit.

⚠️ Its generated test checks that the endpoint answers `200` with a `result`
key and then prints the value. A generated test only *compares* a value when
the endpoint's output has a test shim, so treat these as smoke tests.

⚠️ **The other seven refer to projects that are output from a previous version
of the generator.** The walkthroughs are still accurate about *how to use the
tool*; what has drifted is the committed `projects/` tree each one points at —
its manifest, its Dockerfile labels and its dependency list. Those are being
regenerated in January. Until then, read a walkthrough for the shape of the
answers rather than expecting the project beside it to match. See
[About the examples](../README.md#about-the-examples-in-projects).

The other models also pull multi-gigabyte weights and several want a GPU.

---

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
