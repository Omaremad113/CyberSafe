
# CyberSafe


## Video Demo

My video demonstration of CYBERSAFE:

[Watch the video](https://drive.google.com/file/d/1RrVT1a7HWBSRzEh1lMrCDqdE-w6qu8EK/view?usp=sharing)


## Description

CyberSafe is a Python-based cybersecurity learning and research application developed as my CS50P final project.

The application allows users to research cybersecurity topics using online sources, learn about different concepts, take automatically generated quizzes, and track their learning progress.

I created CyberSafe to make cybersecurity education more interactive and accessible. Rather than relying entirely on information manually written into the program, it retrieves information from online sources and saves research locally for future use.

## Features

**1. Research Engine**

Users can enter cybersecurity topics and receive information gathered from trusted sources, including OWASP, CISA, NIST, and Cisco. Wikipedia is also used as a supplementary background reference.

The program displays source names, article titles, and links so users can explore the original information.

**2. Automatic Knowledge Base**

CyberSafe uses `knowledge_base.json` to store research results.

When a user searches for a topic, the application first checks whether that topic has already been researched.

- If the topic exists in the knowledge base, the saved information is displayed.
- If it is a new topic, CyberSafe searches online sources.
- The retrieved information and its sources are automatically saved to the JSON file.

This reduces repeated searches and allows previously researched information to remain available between program sessions.

**3. Learning Section**

Users can enter cybersecurity topics and receive learning material retrieved from online sources.

After successfully retrieving a lesson, CyberSafe records it in the user's progress.

**4. Quiz System**

CyberSafe generates quiz questions using sentences extracted from retrieved research material.

Users answer questions in their own words. The application uses keyword matching and predefined synonyms to estimate whether important concepts are included in their answers.

At the end of each quiz, users receive their score, feedback, and reference answers when important concepts are missing.

**5. Progress Tracking**

The application uses `progress.json` to save:

- Completed lessons.
- Quiz scores.
- Quiz history.
- Overall quiz accuracy.

This information remains available when the application is restarted.

**6. Self-Testing**

CyberSafe includes built-in self-tests to check important functionality, including trusted-domain validation, topic normalization, answer checking, and JSON file operations.

## How It Works

CyberSafe is written in Python and uses several external libraries:

- `requests` for HTTP requests.
- `beautifulsoup4` for extracting webpage content.
- `ddgs` for searching online sources.
- `json` for storing research and progress data.
- `re` for text processing and keyword extraction.

The application is divided into separate functions to make the code easier to maintain and test.

Research results are stored locally in a JSON knowledge base, while user progress is stored separately.

## Design Choices

I chose Python because of its simplicity and its extensive libraries for web requests, data processing, and file management.

I separated the application into functions for research, learning, quizzes, progress tracking, and testing.

I also chose to use established cybersecurity organizations as preferred research sources to help users find reliable educational material.

For quiz evaluation, I implemented keyword-based matching and predefined synonyms instead of depending on a paid artificial intelligence API. This makes the application usable without requiring an AI subscription or API key.

## Running the Program

Install the required dependencies:

`pip install requests beautifulsoup4 ddgs`

Run the application:

`python project.py`

## Project Files

- `project.py`: Main application.
- `test_project.py`: Automated tests.
- `README.md`: Project documentation.
- `knowledge_base.json`: Stores previously retrieved research.
- `progress.json`: Stores completed lessons and quiz results.
- `requirements.txt`: Lists required Python packages.

## Future Improvements

Possible future improvements include more advanced answer evaluation, additional cybersecurity learning materials, a graphical user interface, and more detailed progress reports.

# pytest cache directory #

This directory contains data from the pytest's cache plugin,
which provides the `--lf` and `--ff` options, as well as the `cache` fixture.

**Do not** commit this to version control.

See [the docs](https://docs.pytest.org/en/stable/how-to/cache.html) for more information.
