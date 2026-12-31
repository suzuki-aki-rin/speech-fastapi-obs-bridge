# speech-fastapi-obs-bridge

Sends speech-recognition text to OBS browser source by using FastAPI.

## Overview

[![Watch the video](https://img.youtube.com/vi/tMdX_syaPS4/maxresdefault.jpg)](https://youtu.be/tMdX_syaPS4)

## Environment

Confirmed in the following environment.

- Ubuntu 26.04
- Python 3.14

## Depenedency

1. Google Chrome is used for voice recognition.

1. To use additional features:

    1. Voicevox a Text-to-Speeach engine
    See  <https://github.com/VOICEVOX/voicevox_engine#docker-%E3%82%A4%E3%83%A1%E3%83%BC%E3%82%B8>

    1. Translator

        1. GAS
          There is only a configureation for LanguageApp.translate in Goolgle Apps Script.
          Show procedure for the translator
            1. Make Google Apps Script project and the following script.
            1. Get the script ID and set the ID for this app

        1. plamo translator
        Use the server feature of plamo-translator-cli from PyPi.

          ```javascript
          // gas 
          function doGet(e) {
          const params = e.parameter
          const translatedText = LanguageApp.translate(params.text, params.source, params.target);
          const output = ContentService.createTextOutput();
          output.setMimeType(ContentService.MimeType.TEXT);
          output.setContent(translatedText);
          return output;
          }
          ```

```bash
makedir -p ./secrets
echo "script ID" > ./secrets/gas_id
```

1. Enable translator feature

```toml ./app/config/app_config.toml
#  SECTION:============================================================= 
#            Configs, Added featrues     
#  ===================================================================== 

[translation]
enable = false # → true
```

## Usage

1. Modify the config file to disable
additional features. They depends on other modules.

```toml ./app/config/app_config.toml
#  SECTION:============================================================= 
#            Configs, Added featrues     
#  ===================================================================== 

# logging selected values
[logging]
enable = true  # → false

[translation]
enable = true # → false

# Voicevox
[voicevox]
enable = true # → false
```

1. Install pypi packages via requirements.txt.

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

```

1. python run.py

```bash
python run.py
# Or use Python binary renamed.
# this binary name is used for OBS sound captrue app name.
voicevox_subtitle run.py
```

1. Open <http://localhost:8000/obs-speech-overlay> (if not configured) with your web browser or OBS browser source.
2. Open <http://localhost:8000/speech-recognition> with Google Chrome.
3. Speak something to microphone.

## Configure output appearance

Modify ./app/static/css/obs-speech-overlay.css or ./app/templates/obs-speech-overlay.html
