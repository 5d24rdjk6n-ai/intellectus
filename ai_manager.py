import ollama
import json
import os
import dotenv

dotenv.load_dotenv()
OLLAMA_HOST = os.environ.get("OLLAMA_HOST")

ollama_client = ollama.Client(host=OLLAMA_HOST)

#Determine if the user want to create a module specification, create a lesson, ask a question about a topic or use the assesment features
def query_intent_classifier(chat):
    response = ollama_client.chat(
        model="intent_classifier:latest",
        messages=[{"role":"user", "content":chat}],
        format="json",
        think=False
    )
    return json.loads(response["message"]["content"])

# Send the users chat to the module leader AI
def query_module_leader(chat):
    response = ollama_client.chat(
        model="module-leader:latest",
        messages=[{"role":"user", "content":chat}],
    )
    return response["message"]["content"]

def query_reviewer(module_specification,lesson_markdown):
    query = f"The lesson the lecturer generated is: {lesson_markdown}. The related Module Specification is: {module_specification}"

    response = ollama_client.chat(
        model="academic_reviewer:latest",
        messages=[{"role":"user", "content":query}],
        format="json"
    )
    return json.loads(response["message"]["content"])

# Send the users chat to the lecturer ai for lesson creation
def query_lecturer(module_specification, chat):
    chat = f"{module_specification}.{chat}"

    response = ollama_client.chat(
        model="lecturer:latest",
        messages=[{"role":"user", "content":chat}]
    )
    return response["message"]["content"]

# Send the module specification generated my module leader to the module-identity-agent to get the module name
def query_module_identity_agent(module_specification):
    response = ollama_client.chat(
        model="module-identity-agent:latest",
        messages=[{"role": "user", "content": module_specification}],
        format="json",
        think=False
    )
    json_response = json.loads(response["message"]["content"])
    module_name = json_response.get("module_name")
    directory = json_response.get("directory_name")

    return module_name, directory

def query_file_naming_agent(file):
    response = ollama_client.chat(
        model="file_name_agent:latest",
        messages=[{"role": "user", "content": file}],
        think=False
    )
    return response["message"]["content"]