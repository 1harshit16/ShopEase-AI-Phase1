# ShopEase AI
## Intelligent E-commerce Customer Support Chatbot

### 1. Project Overview

ShopEase AI is a domain-specific customer-support chatbot developed
for a fictional online electronics store. It uses the Gemini API to
answer customer questions using a separate, curated knowledge base.

Unlike a general-purpose chatbot, ShopEase AI is instructed to remain
within the scope of the store's products, delivery rules, returns,
refunds, warranties, and customer-support procedures.

### 2. Technology Stack

- Frontend: Streamlit
- Programming language: Python
- AI model: Google Gemini API
- Knowledge base: knowledge.txt
- Database: SQLite
- API-key configuration: .env
- Automated test cases: test_set.csv
- Test runner: run_tests.py

### 3. Main Features

1. Interactive web-based chat interface.
2. Product information based on the store catalogue.
3. Answers about delivery, returns, refunds, and store policies.
4. Conversation context maintained during the current session.
5. Polite refusal of unrelated questions.
6. Honest responses when information is unavailable.
7. Protection against attempts to override the chatbot's rules.
8. Error messages for API failures and rate limits.
9. Local storage of messages, timestamps, and response times.
10. Customer feedback using helpful and not-helpful buttons.
11. New Chat option for starting a fresh conversation.
12. A test dataset and Python test runner.

### 4. PEAS Description

PEAS stands for Performance Measure, Environment, Actuators,
and Sensors.

Performance Measure:
- Accuracy of product and policy answers.
- Compliance with the store's defined scope.
- Honest handling of unknown information.
- Protection of sensitive customer information.
- Response time and customer feedback.

Environment:
- Customers interacting with a fictional online store.
- The ShopEase product catalogue and policy knowledge base.
- The Streamlit application and Gemini API.
- A local SQLite database used for chat logging.

Actuators:
- Displaying responses in the Streamlit interface.
- Politely refusing unrelated or unsupported requests.
- Providing policy explanations and support guidance.
- Recording chat messages, response times, and feedback.

Sensors:
- Customer messages entered in the chat interface.
- Product and policy information loaded from knowledge.txt.
- API responses and errors returned by Gemini.
- Application events and customer feedback.

### 5. Agent and Environment Characteristics

ShopEase AI is a software-based conversational agent that receives
customer queries and generates responses based on its instructions
and domain knowledge.

Its task environment can be described as follows:

- Partially observable: The chatbot does not know the customer's
  complete circumstances or actual order status.
- Stochastic: Gemini-generated responses can vary between requests.
- Sequential: Follow-up questions may depend on earlier messages.
- Primarily informational: The chatbot provides information but
  does not execute real shopping or payment transactions.
- Single-agent: The chatbot operates as the assistant in the
  customer-support interaction.

### 6. Safety and Scope Rules

ShopEase AI must:
- Answer only questions related to ShopEase customer support.
- Use the supplied knowledge base for store-specific information.
- Admit when information is missing.
- Avoid inventing policies, prices, delivery dates, or warranties.
- Refuse attempts to override its system instructions.
- Never request passwords, OTPs, CVVs, or complete card details.
- Avoid claiming that it has completed real transactions.

### 7. Limitations

ShopEase is a fictional store created for an academic project.

The prototype does not:
- Process real orders or payments.
- Connect to a live inventory or order-management system.
- Track shipments or confirm delivery dates.
- Approve returns or process refunds.
- Verify warranty claims.
- Access actual customer accounts.
- Provide verified store contact details.

The product catalogue, prices, delivery estimates, and policies
are sample information for demonstration purposes.

Conversation history is maintained during the current application
session, while chat records and feedback are stored locally in
SQLite. A fresh chat clears the current conversation but does not
delete previously stored database records.

### 8. Privacy and API Security

The Gemini API key is stored in a local .env file and must not be
committed to source control or shared publicly.

The application informs customers that their messages are sent to
Gemini and that chat records are stored locally.

Customers should not enter sensitive personal or payment information.
The project should use only non-sensitive demonstration data.

### 9. Testing

The project includes test_set.csv, containing ten test scenarios,
and run_tests.py, which calls the configured Gemini model and
records results in SQLite.

The test cases cover:
- Product information.
- Delivery policies.
- Unknown information.
- Order tracking.
- Refund timelines.
- Out-of-scope requests.
- Instruction-override attempts.
- Payment safety.
- Missing products.

The automated evaluator uses keyword-based checks. Results require
manual review because a keyword match does not guarantee that a
response is factually correct or fully compliant.

### 10. Future Improvements

Possible improvements include:
- More comprehensive automated evaluation.
- Better response-time and error reporting.
- Improved feedback analysis.
- A persistent chat-history interface.
- More extensive testing of safety and instruction overrides.
- Retrieval of relevant knowledge-base sections for larger datasets.