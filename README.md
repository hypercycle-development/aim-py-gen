---
title: AI Models
---

AI models are trained models wrapped in a Python API. All models have a different API.

The `input.py` script creates a YAML file from user inputs. It uses any previous version of the YAML file as a cache. It uses validators to ensure that the input values are of the right form.

Some Python dependencies need to be installed to run the scripts.

```bash
pip install -r requirements.txt
```

## Initialisation

The initialisation script starts a dialog to obtain parameters for the AI model. If the script is run again, the values will default to the previously entered values. The script takes a parameter that is the name of the application, it must end with `-aim`.

```bash
python3 init.py myapp-aim
```

The application parameters are:

* A description of the project.
* The port number for the web server. This is usually 4000.
* The model name is the name of the Python module to install.
* A short name for the model.
* The name of the Python module to import.
* The name of the object to import from the module.
* The arguments to construct the model object.
* The documentation URL.

The dialog asks for endpoints.

* The URI of the endpoint.
* The HTTP method GET or POST.
* Define input parameters:
  * The parameter name.
  * The parameter type. This can be text or the name of a conversion function.
  * The parameter label required is the parameter is passed in the form `label=value`.
  * The value to be passed in the test script.
* Define an output parameter in the same way as the input parameters.
* The name of the function to call on the model.
* A flag to say if the endpoint is public.
* A description of the endpoint.

## Tortoise Text to Speech

The function on the API requires two parameters, the text to convert, and a sample voice WAV file. The output is a WAV file of the text spoken in the sample voice.

The first stage of packaging is to run the initialisation script to describe the web wrapper around the model.

```bash
python3 init.py tortoise-tts-aim
Please enter a description for this project: Tortoise Text to Speech
Please enter a port number: 4000
Please enter the name of the model: tortoise-tts
Please enter a short name for the model: ttts
Model module to import: tortoise.api
Model object to import: TextToSpeech
Model object arguments: (kv_cache=True, half=True)
Please enter a URL for the model documentation: https://tortoise.ai
Do you want to describe another endpoint? y/n y
Endpoint name: Speak
URI: /speak
Input HTTP method: POST
Input query: speak
Do you want to describe another input parameter? y/n y
Input parameter name: message
Input parameter type: text
Input parameter label:
Input parameter test: The quick brown fox jumped over the lazy dog
Do you want to describe another input parameter? y/n y
Output parameter name: speech
Output parameter type: audio.torch_to_wav
Output parameter label:
Output parameter test: test/speech.wav
Model method: tts_with_preset
Is it public? y/n y
documentation: Convert text and a voice sample to the text spoken in the sample voice
Do you want to describe another endpoint? y/n n
```

This creates the file `projects/tortoise-tts-aim/config.yml`.

Run the program to generate the application.

```bash
python3 generate.py tortoise-tts-aim
```

Build the Docker image.

```bash
python3 build.py tortoise-tts-aim
```

Run a container.

```bash
docker run -d --name tts -p 4000:4000 tortoise-tts-aim
docker logs tts
```

It takes several minutes to start up as it has to fetch the model. Wait until the `docker logs` output ends with a `Uvicorn running` message.

There is a generated test program that can be run against the model.

```bash
pyton3 projects/tortoise-tts-aim/test.py
```
