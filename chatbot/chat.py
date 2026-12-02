
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

# Initialize Groq model
model = init_chat_model(
    "openai/gpt-oss-120b",
    model_provider="groq",
)

# Generate response
response = model.invoke("HOW TO BORN A BABY")

print(response.content)
