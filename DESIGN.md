# Clinical Assistant — Design Document

## Problem
Doctors need a conversational AI assistant that can:
- Create and manage patient records
- Review patient history
- Create diet plans
- Make decisions about which action to take

## What Makes It Agentic
- Tool use: LLM calls database functions
- Memory: conversation history + persistent database
- Decision making: LLM decides which tool to call
- Multi-step reasoning: multiple tool calls per message

## Tools
1. create_patient_record(name, age, gender, symptoms)
2. get_patient_history(patient_name)
3. add_visit(patient_name, symptoms, diagnosis, notes)
4. create_diet_plan(patient_name, conditions)
5. search_patients(query)

## Tech Stack
- FastAPI backend
- GPT-4o-mini with function calling
- SQLite database via SQLAlchemy
- Streamlit frontend
- No LangChain/LangGraph — built from scratch first

## Success Criteria
Doctor can have a natural conversation and the agent
correctly decides which tool to call, executes it,
and responds with results.