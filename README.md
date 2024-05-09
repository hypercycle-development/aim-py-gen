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
* Python module to import.
* Name of the object to import from the module.
* Arguments to construct the model object.
* Documentation URL.

Endpoints (multiple endpoints are possible).

* URI (endpoint address)
* The HTTP method (GET or POST)
* Input parameters:
  * Name
  * Type (text or conversion function name)
  * Label (if required for passing, e.g., `label=value`)
  * Test value (used for testing)
* Output parameter (similar to input parameters)
* Model function to call
* A flag to say if the endpoint is public
* A description of the endpoint

## Example: Tortoise Text-to-Speech (TTS)
This example demonstrates creating a web app to use the Tortoise TTS model.

The function on the API requires two parameters, the text to convert, and a sample voice WAV file. The output is a WAV file of the text spoken in the sample voice.

The first stage of packaging is to run the initialisation script to describe the web wrapper around the model.

### 1. Run Initialisation:

  ```bash
    python3 init.py tortoise-tts-aim
  ```
  
  Follow the prompts to provide details about your project and the model.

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

  This creates a configuration file `projects/tortoise-tts-aim/config.yml`.

### 2. Generate Application:
  
  Run the program to generate the application.

  ```bash
    python3 generate.py tortoise-tts-aim
  ```
  
  This creates a various files and an entry point at `projects/tortoise-tts-aim/app/main.py` where you can start developing your aim custom features.
  
### 3. Build Docker image

  ```bash
    python3 build.py tortoise-tts-aim
  ```

### 4. Run the AIM in a Docker Container

  ```bash
    docker run -d --name <container_name> -p 4000:4000 tortoise-tts-aim
    docker logs <container_name>
  ```

It takes several minutes to start up as it has to fetch the model. Wait until the `docker logs` output ends with a `Uvicorn running` message.

There is a generated test program that can be run against the model.
### 5. Test the Application

  ```bash
    pyton3 projects/tortoise-tts-aim/test.py
  ```
