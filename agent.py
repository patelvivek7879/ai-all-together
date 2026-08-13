from openai import OpenAI

client = OpenAI()

tools = [{
    "type": "function",
    "function":{
        "name": "search_docs",
        "description": "Search internal engineering documentation",
        "parameters":{
            "type": "object",
            "properties":{
                "query":{
                    "type":"string"
                }
            },
            "required":["query"]
        }
    }
    },
    {
        "type": "function",
        "function": {
            "name": "get_project_owner",
            "description": "Get the owner of an engineering project",
            "parameters": {
                "type": "object",
                "properties": {
                    "project": {
                        "type": "string"
                    }
                },
                "required": ["project"]
            }
        }
    }]

def run_agent(user_question):

    messages = [{
        "role": "system",
        "content": """
           You are an engineering assistant.

           Use internal documentation when answering
           technical questions.

           Use project tools when project ownership
           or Jira information is required.

           Do not invent information.
           """
    },{
        "role": "user",
        "content": user_question
    }
    ]

    while True:
            
        response = client.chat.completions.create(
            model="gpt-4.1",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        message = response.choices[0].message

        if not message.tool_calls:
            return message.content


        messages.append(message)

        for tool_call in message.tool_calls:

            name = tool_call.function.name

            arguments = json.loads(
                tool_call.functions.arguements
            )

            if name == "search_docs":
                result = search_docs(
                    arguments["query"]
                )

            elif name == "get_project_owner":

                result = get_project_owner(
                    arguments["project"]
                )

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })