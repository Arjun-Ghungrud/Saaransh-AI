from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage,SystemMessage,HumanMessage
load_dotenv()

# Initialize Groq model
model = init_chat_model(
    "openai/gpt-oss-120b",
    model_provider="groq",
)
messages=[
    SystemMessage(content="You are a helpful assistant."),
]
# Generate response
print("----------------welcome type 0 to exit----------------")
while True:
    
    prompt=input("You: ")
    messages.append(HumanMessage(content=prompt))
    if(prompt=="0"):
        break
    response = model.invoke(messages)
    messages.append(AIMessage(content=response.content))
    print("Bot:", response.content)
print(messages)