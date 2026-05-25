Official repo of 《OmniPhys: A Unified Multimodal Benchmark for Physics Understanding and Generation》

# Physics Exam Dataset Demo

This repository contains a demo of the code and a sample of the dataset used in our physics exam paper project. It provides an overview of how we collected, cleaned, and processed exam questions.

## Repository Structure

- `data/`
  - `sample_200.jsonl`: A sample of 200 data points extracted from the raw dataset, showcasing the structure of our JSONL files.
- `code/`
  - `cleaning/`: Scripts used for cleaning and filtering the raw data (e.g., parsing, counting, and filtering out incomplete questions).
  - `tagging/`: Scripts used for adding knowledge tags and organizing questions by chapter.
  - `test_gemini.py`: A demonstration of how we integrated with the Gemini API for tasks like OCR or semantic parsing.

## How to Use

1. **Explore the Data**: Check the `data/sample_200.jsonl` file. Each line is a JSON object containing the text, metadata, and (if applicable) image references for a single question.
2. **Run Cleaning Scripts**: To see how the data is processed, you can look at `code/cleaning/cleaner_1.py`. It is built to take raw JSONL files and output cleaned versions.
3. **API Integration**: The file `code/test_gemini.py` contains sample code showing how we use LLM APIs to process the questions. Make sure to set your API keys if you intend to run it locally.

## License

This project is licensed under the MIT License.
