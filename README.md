- feedback-analyzer
AI-powered customer feedback analyzer using Python, MySQL and Gen AI : A Python app that reads customer reviews, hides private details like emails and phone numbers, stores them in MySQL, and uses AI to find if feedback is positive or negative.

- AI-Powered Customer Feedback Analyzer
Companies get hundreds of product reviews, and reading them one by one takes forever. This project does that work automatically.
It reads customer reviews from a CSV file, cleans the text, and hides private details like emails and phone numbers. Later, it will store the reviews in a MySQL database and use AI to tell whether each review is positive, negative, or neutral.

-Tech stack
Python, MySQL, Generative AI, Git

- How to run
1. Install Python 3.9 or higher
2. Download this project
3. Run this in your terminal:

python feedback_core.py

The program reads `reviews.csv` and creates a report in `report.txt`.

- What it does so far
- Reads reviews from a CSV file
- Cleans the text
- Hides emails and phone numbers to protect privacy
- Skips bad rows (like an empty review) and records them in a log file instead of crashing
- Creates a simple report with sentiment counts and average rating per product

- Progress
- [x] Step 1: Python core (OOP, file handling, exception handling)
- [ ] Step 2: MySQL database
- [ ] Step 3: Connect Python to MySQL
- [ ] Step 4: AI sentiment analysis
- [ ] Step 5: Security and privacy checks
- [ ] Step 6: Simple web page to view results

- What I learned
- Writing clean Python with classes and functions
- Handling errors so the program keeps running
- Protecting customer privacy before using AI
