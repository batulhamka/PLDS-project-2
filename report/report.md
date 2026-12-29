# Lebanese University
## Faculty of Sciences
### Programming Languages for Data Science – 2026–2027

# Project 2: Single Multimodal LLM Pipeline

**Instructor:** Dr. Hussein Hazimeh  
**Project topic:** Analysis of Arab-Lebanese Singers and Their Digital Content on Instagram

**Team members:**
- Batul – Text analysis
- Zahraa – Image analysis
- Laya – Audio analysis

**GitHub repository:**  
https://github.com/batulhamka/PLDS-project-2

---

# Abstract

This project presents a multimodal Large Language Model (LLM) pipeline for analysing social media content related to Arab-Lebanese singers. It explores how a single model family can be used to process different types of media: text, images, and audio.

The project is divided into three tasks. The text component performs sentiment analysis and Named Entity Recognition (NER) on social media comments. The image component identifies objects and extracts their attributes. The audio component converts speech into text transcripts.

Google Gemini is used across the three tasks through task-specific prompts and Python modules. The project combines data preparation, prompt-based analysis, structured outputs, response validation, and output generation.

The implemented pipeline was successfully executed on 562 comments, 13 images, and 5 audio tracks. The execution logs reported zero invalid responses across the three analysis stages. These results demonstrate that the implemented workflow can process the collected datasets. However, response validity does not by itself establish semantic accuracy; further manual evaluation is necessary to assess the quality of the model's predictions.

---

# 1. Introduction

Social media platforms provide a large amount of multimedia content through comments, photographs, and videos. This content can offer insight into how audiences interact with public figures, including singers and other artists.

Analysing this information manually can be time-consuming because each media type requires a different form of processing. Text requires language understanding, images require visual recognition, and audio requires speech recognition.

The goal of this project is to build a multimodal pipeline using a single LLM model family to handle these different types of input. The selected model is Google Gemini, which provides text, image, and audio processing capabilities through its API.

The project focuses on content related to Arab-Lebanese singers and their digital presence on Instagram. It applies three analysis tasks within one Python project and organises the results into structured output files.

## 1.1 Project Objectives

The main objectives are:

- Collect and prepare social media data for analysis.
- Perform sentiment analysis on comments.
- Extract named entities from text.
- Identify objects in images and describe their attributes.
- Transcribe speech from audio tracks.
- Use the same Gemini model family across the three tasks.
- Organise the implementation into reusable Python modules.
- Generate structured outputs that can be inspected and evaluated.

## 1.2 Project Scope

The project covers three modalities:

1. **Text:** Instagram comments.
2. **Images:** Images related to the selected singers.
3. **Audio:** Audio tracks containing speech or vocal content.

The project focuses on implementing and testing the pipeline. It does not claim that the model's predictions are fully accurate without a separate ground-truth evaluation.

---

# 2. Data Collection and Preparation

The project uses three datasets corresponding to the three modalities.

## 2.1 Text Dataset

The text dataset contains Instagram comments related to the selected Arab-Lebanese singers.

The project includes raw and cleaned comment files:

- `data/comments_raw.csv`
- `data/comments.csv`

The cleaned comments are used as input to the text analysis module. Keeping raw and cleaned data separate makes it possible to preserve the original collected information while using a prepared dataset for analysis.

The final execution processed **562 comments**.

## 2.2 Image Dataset

The image dataset is stored in:

`data/images/`

The project contains 13 collected JPEG images. These images are used as input to the vision analysis component.

The image task focuses on identifying objects and extracting descriptive attributes. The required image analysis format is based on the project's specification, which asks for three objects per image and their associated attributes.

Before submission, the team should verify that all 13 image results contain the required three objects and the same attribute fields specified by the assignment.

## 2.3 Audio Dataset

The audio files are stored in:

`data/audio/`

The project contains five WAV audio tracks. They are processed by the audio transcription component using Gemini.

The project specification requires audio samples to fall within the required duration range. The duration of each submitted audio file should therefore be checked and documented in the final data table.

## 2.4 Data Summary

| Modality | Dataset | Number processed |
|---|---|---:|
| Text | Instagram comments | 562 |
| Images | JPEG images | 13 |
| Audio | WAV tracks | 5 |

The datasets are stored locally in the repository so that the analysis pipeline can be executed without repeating the collection process.

---

# 3. Model Selection

## 3.1 Selected Model

The project uses the Google Gemini API, with the configured model:

**`gemini-3.5-flash-lite`**

The same configured Gemini model is used for the text, image, and audio tasks.

The model was selected as the common model for the project because it supports multimodal input and can be accessed through a Python API. This allows the project to use one model family rather than combining separate specialised models for each task.

## 3.2 Reasons for Selection

The selection was based on the following considerations:

- **Multimodal capabilities:** The project requires processing text, images, and audio.
- **Arabic-language use:** Arabic and Lebanese Arabic content is important to the project's dataset.
- **API integration:** The Gemini API can be integrated into a Python workflow.
- **Practical execution:** Using an API-based model avoids requiring the team to run a large model locally.
- **Common model family:** The same configured model can be used across the three tasks.

The team should document the model version, API configuration, pricing information, and rate-limit considerations in its Notion model log. Pricing and rate limits can change, so they should be recorded using the information available during the project.

---

# 4. System Architecture and Methodology

## 4.1 General Architecture

The project is organised into separate Python modules for each modality. Each module reads its input data, loads the corresponding prompt, communicates with Gemini, and saves the resulting output.

The main execution file is:

`run_pipeline.py`

It launches the three analysis stages sequentially:

1. Text analysis.
2. Image analysis.
3. Audio transcription.

The pipeline uses the project root as the working directory and configures the Python import path so that the modules can access the project packages.

## 4.2 Text Analysis

The text analysis component processes the cleaned Instagram comments.

Input:

`data/comments.csv`

Prompt:

`prompts/text_analysis.txt`

The task includes:

- Sentiment analysis.
- Named Entity Recognition.
- Structured output generation.
- Response validation.

The results are saved in:

- `outputs/text_results.csv`
- `outputs/figures/sentiment.png`
- `outputs/tables/top_entities.csv`

The text analysis code is located in:

`src/text/analyze_comments.py`

## 4.3 Image Analysis

The image analysis component processes the images stored in `data/images/`.

Prompt:

`prompts/vision.txt`

For each image, Gemini is instructed to identify objects and extract their attributes in a structured format.

The required task format includes three objects per image, with attributes matching the project specification.

The image analysis module is located in:

`src/vision/analyse_images.py`

The generated results include:

- `outputs/image_objects.json`
- Annotated images in `outputs/annotated/`

The JSON output stores the structured object analysis, while the annotated images provide a visual representation of the results.

## 4.4 Audio Transcription

The audio component processes the WAV files stored in `data/audio/`.

Prompt:

`prompts/speech.txt`

Gemini is used to generate text transcripts from the audio input. The task aims to preserve the spoken content as accurately as possible.

The audio transcription module is located in:

`src/speech/transcriber.py`

The outputs include transcript files and usage information under the `outputs/` directory.

## 4.5 Prompt Engineering

The project uses a separate prompt for each task:

| Task | Prompt file | Purpose |
|---|---|---|
| Text | `text_analysis.txt` | Sentiment analysis and NER |
| Images | `vision.txt` | Object identification and attribute extraction |
| Audio | `speech.txt` | Speech transcription |

Separating prompts from the Python implementation makes them easier to inspect and modify without changing the main program logic.

The prompts are designed to guide Gemini toward structured responses suitable for downstream processing.

## 4.6 Implementation Structure

The project uses separate components for the different tasks:

- `src/llm/` contains LLM-related code.
- `src/text/` contains text analysis code.
- `src/vision/` contains image analysis code.
- `src/speech/` contains audio transcription code.
- `src/scraping/` contains data collection and preparation scripts.

The task-specific components use the Gemini API. They are organised into separate modules rather than being implemented as one single class containing all three task methods.

This modular structure separates the responsibilities of each modality while allowing the main pipeline to execute them as one workflow.

---

# 5. Implementation Details

## 5.1 Programming Environment

The project is implemented in Python and uses a collection of libraries for API access, data processing, validation, image handling, and visualisation.

The main dependencies include:

- `google-genai` for Gemini API access.
- `pydantic` for structured response validation.
- `pandas` for tabular data processing.
- `Pillow` for image handling.
- `matplotlib` for visualisation.
- `python-dotenv` for environment-variable configuration.
- `apify-client` and `yt-dlp` for relevant data collection workflows.

The dependencies are listed in `requirements.txt`.

## 5.2 API Configuration

The project uses environment variables to keep API credentials outside the source code.

The `.env` file contains the Gemini API key, model name, and Apify token. The `.env.example` file provides a template without real credentials.

The actual `.env` file should not be committed to the public repository.

## 5.3 Response Handling

The project uses structured responses for the analysis tasks and includes validation of model outputs.

Validation is important because model responses may not always follow the expected format. The pipeline records invalid responses in its execution logs.

The implementation also includes error-handling mechanisms in its task components. The precise caching, retry, and token-accounting behaviour should be described according to the actual implementation in each module.

---

# 6. Experimental Results

## 6.1 Pipeline Execution

The complete pipeline was executed using:

```bash
python run_pipeline.py
```

The execution completed all three analysis stages successfully.

The observed results were:

| Task | Input processed | Execution result |
|---|---:|---|
| Text analysis | 562 comments | Successful |
| Image analysis | 13 images | Successful |
| Audio transcription | 5 tracks | Successful |

The logs reported:

- 562 out of 562 comments analysed.
- 13 images analysed.
- 5 audio tracks processed.
- Zero invalid responses reported in the text task.
- Zero invalid responses reported in the image task.
- Zero invalid responses reported in the audio task.
- No failed images or audio tracks reported.

These results describe successful execution and response-format validation. They should not be interpreted as proof that every sentiment label, named entity, detected object, or transcript is semantically correct.

## 6.2 Text Analysis Results

The text component processed 562 comments and generated a structured output file.

The sentiment visualisation is saved at:

`outputs/figures/sentiment.png`

The detailed text results are saved at:

`outputs/text_results.csv`

**Insert the actual sentiment distribution here.** Use the generated results to report the number or percentage of positive, negative, and neutral comments. Do not estimate these values.

The most frequent extracted entities can be presented using:

`outputs/tables/top_entities.csv`

**Insert two or three actual examples of extracted entities here**, with their corresponding categories.

## 6.3 Image Analysis Results

The vision component successfully processed 13 images.

The structured results are saved in:

`outputs/image_objects.json`

Annotated images are saved in:

`outputs/annotated/`

**Insert two or three examples from the actual JSON output here.** For each example, identify the image, the detected objects, and the attributes returned by Gemini.

The team should also verify that the required number of objects and attribute fields are present for every image.

## 6.4 Audio Transcription Results

The audio component successfully processed five tracks.

The transcripts are stored in the output transcript directory.

**Insert two short examples from the generated transcripts here.** Include the corresponding audio filename and indicate whether the transcript contains Arabic, Lebanese Arabic, or another language, based on the actual audio.

The transcripts should be manually checked against the audio before making claims about transcription accuracy.

## 6.5 Result Interpretation

The successful execution demonstrates that the three analysis modules can be run through one main pipeline and that the generated outputs can be saved for further inspection.

The zero-invalid-response result indicates that the responses passed the implemented validation checks. It does not measure the correctness of the model's interpretation.

A more complete evaluation would require manually annotated reference data and a comparison between the model outputs and those references.

---

# 7. Limitations and Challenges

Several limitations should be considered when interpreting the results.

## 7.1 Arabic and Lebanese Dialect

Arabic social media content may contain dialectal expressions, spelling variations, informal language, and mixed Arabic-English text. These characteristics can affect sentiment classification, entity extraction, and speech transcription.

## 7.2 Model-Generated Results

Gemini generates predictions based on the supplied input and prompts. A response that follows the required JSON format may still contain incorrect or incomplete information.

Manual inspection is therefore important, particularly for image attributes, named entities, and audio transcripts.

## 7.3 Dataset Size

The project processes a limited dataset of 562 comments, 13 images, and 5 audio tracks. These results should not be treated as representative of all Arab-Lebanese singers or all Instagram users.

## 7.4 API Dependency

The analysis depends on an external API. Availability, response time, usage limits, and pricing can affect execution.

## 7.5 Evaluation

The project reports execution and validation results. A full quantitative accuracy evaluation would require ground-truth labels for the text, image, and audio datasets.

---

# 8. Conclusion and Future Work

This project implemented a multimodal LLM pipeline for analysing social media content related to Arab-Lebanese singers.

The workflow uses Google Gemini across three tasks: sentiment analysis and NER, image object and attribute extraction, and audio transcription.

The pipeline was successfully executed on 562 comments, 13 images, and 5 audio tracks. The execution logs reported zero invalid responses across the three tasks.

The project demonstrates how different media types can be processed within a shared Python workflow using a common multimodal model family.

Future improvements could include:

- Increasing the size and diversity of the datasets.
- Performing manual evaluation of the generated results.
- Measuring task-specific accuracy using annotated reference data.
- Improving handling of Lebanese dialect and informal Arabic.
- Improving consistency in API usage and logging across all tasks.
- Comparing Gemini outputs with human annotations.

---

# 9. Team Contributions

The project was divided into three main task areas:

| Team member | Main responsibility |
|---|---|
| Batul | Text analysis |
| Zahraa | Image analysis |
| Laya | Audio transcription |

All team members contributed to the overall project development and integration.

**Before submission:** Each member should review this section and confirm that it accurately describes their actual work. Add any shared responsibilities, such as data collection, prompt development, testing, integration, or documentation, where appropriate.

---

# 10. Project Repository and Supporting Documentation

The source code, prompts, datasets, and generated outputs are organised in the project repository:

https://github.com/batulhamka/PLDS-project-2

The project also uses Notion for team organisation and project documentation.

**Add the relevant Notion pages or screenshots here**, including:

- Team project page.
- Kanban board.
- Meeting notes.
- Data collection log.
- Model selection log.
- Results page with the GitHub repository link.

These materials provide supporting evidence of the project planning, data collection, model selection, and development process.

---

# References

1. Google. *Gemini API Documentation*. https://ai.google.dev/gemini-api/docs
2. Pydantic. *Pydantic Documentation*. https://docs.pydantic.dev/
3. Pandas. *Pandas Documentation*. https://pandas.pydata.org/docs/
4. Apify. *Apify Documentation*. https://docs.apify.com/

