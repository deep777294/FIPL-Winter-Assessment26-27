---
candidate_name: "Deepanshu Dhawle"
github_repo: "https://github.com/deep777294/FIPL-Winter-Assessment26-27"
llm_models: ["none"]               
embedding_model: "none"          
retrieval: "Word-based weighted similarity search over past tickets and module notes"
storage: ["JSONL files", "JSON files"]                   
extensions_built: []          
avg_cost_usd_per_ticket: 0.0  
p95_latency_seconds: 0.00953  
---
# Report
## 1. Summary

- I developed a Python-based Customer Support Ticket Assistant to simplify complaint management.
- It classifies customer tickets into relevant modules for better organization.
- It checks whether tickets contain sufficient information before processing.
- It searches resolved tickets to find relevant solutions.
- It identifies technical issues and routes them to the development team.
- It provides simple responses to clients while keeping detailed technical information separate for developers. 


## 2. Architecture
The assistant processes each ticket through separate Python modules. The file handler reads the input and the predictor coordinates retrieval, classification, clarity checking, escalation and solution generation. The retriever searches past tickets and module notes to find relevant information.

1. Ticket T-20001 reports a bank upload problem with error code FIN-BANK-014.
2. The ticket belongs to the finance module.
3. The clarity check identifies that a sample bank file is missing.
4. The ticket is AI-solvable for initial guidance, and developer escalation is not required.
5. The response can request a sample file and saved upload profile without assuming the cause.

I chose this multi-step flow to keep classification, source retrieval, clarity checks, and technical escalation separate and easier to test.
```mermaid
flowchart TD
    A[New Support Ticket] --> B[Read Input]
    B --> C[Retrieve Past Tickets and Module Notes]
    C --> D[Classify Module]
    D --> E[Check Clarity]
    E --> F[Check Technical Escalation]
    F --> G[Generate Client-facing Solution]
    G --> H[Final Prediction]
```
## 3. How it decides

R1 – AI solvability: The system checks the ticket type and escalation rules. Routine support issues can receive AI-guided responses using documented solutions. Requests for new reports, training or new features are directed to a human.

R2 – Clarity: The clarity module checks for vague descriptions, short problem statements and missing details. If information is insufficient, it flags the ticket and suggests what details or samples should be requested.

R4 – Developer escalation: The escalation module checks technical indicators and ticket conditions. Issues requiring code-level investigation are routed to the technical team; routine issues remain with support.

R5 – Access control: 
- The view command hides the technical fix by default.
- Only a developer role with matching user and assignment values can see it.
- Asking for the fix in the ticket description does not give access.
- This is not fully secure because users can change the command-line values.
- Raw prediction files also need protection.


## 4. Finding the right sources

When a new ticket comes in, my system searches past resolved tickets and module notes for similar problems.It compares important words and error codes and gives higher scores to more relevant matches. The most relevant results are used to prepare a response.

I used weighted word similarity because it is simple, fast and works with the available data.It also gives more importance to error codes than common words.If no good match is found, the system avoids suggestin an unverified solution.


## 5. Techniques and why

| Technique                |    Simpler option          |         Why I chose it                                | Evidence            |
---------------------------|----------------------------|-------------------------------------------------------|---------------------|
| Weighted word similarity | Basic keyword search       | Gives more importance to error codes and useful words.| Ticket T-20001      |
| Module classification    | Fixed module selection     | Helps identify the correct module automatically       |20 practice tickets  |
| Clarity checking         |Manual checking             | Finds missing details and unclear descriptions     | Clarity F1: 1.0000     |
| Confidence threshold     |Always use the closest match| Avoids suggesting solutions when the match is weak |Citation hit rate 0.8000|



## 6. Results

|    Metric            | Value on practice_tickets |
|----------------------|----------------------------
| solvability_accuracy | 1.0000 |
| clarity_f1           | 1.0000 |
| technical_routing_f1 | 1.0000 |
| citation_hit_rate    | 0.8000 |
|avg_cost_usd_per_ticket| 0.0000|

The system was tested on 20 practice tickets. It performed well on solvability, clarity and technical routing, but some module classifications were incorrect.

Three examples where the system made mistakes:

- T-20003: Predicted finance instead of sales. The module keywords were not matched correctly.
- T-20007: Predicted sales instead of inventory. The classification needs better inventory related keyword handling.
- T-20015: Predicted sales instead of hr_payroll. The system needs better handling of HR r elated terms.

I would improve the module classification rules and test them with more varied ticket descriptions.

I also tested 20 latency samples. Average latency was 7.4 ms and P95 latency was 9.53 ms.


## 7. Limitations and next steps
I assumed that the provided past tickets and module notes were the main trusted sources for generating solutions.
I treated tickets with missing information as eligible for initial AI guidance  while avoiding assumptions about the root cause. 
I also assumed that the CLI role and developer assignment arguments were for demonstration purposes  not production authentication. Finally I measured latency using 20 local practice-ticket samples.
As next steps, I would improve module classification by adding better keywords and testing more ticket examples.I would also add proper user authentication to protect technical information and test the system on a larger dataset.