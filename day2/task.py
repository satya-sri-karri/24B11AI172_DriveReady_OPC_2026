import os
import json
from functools import wraps
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import tool

if not os.getenv('GROQ_API_KEY'):
    from google.colab import userdata
    os.environ['GROQ_API_KEY'] = userdata.get('GROQ_API_KEY')
llm = ChatGroq(model='openai/gpt-oss-120b', temperature=0)

SYSTEM = '''You are EventNest AI, an English-only event equipment rental assistant.
Explain equipment choices, setup needs and event safety in simple language.
Ask about date, venue, guest count and budget when needed.
You have no live availability, rates or confirmed reservations.
Do not invent stock, supplier guarantees or event permissions.
Recommend a venue safety check and staff verification before booking.'''

prompt = ChatPromptTemplate.from_messages([
    ('system', '''Classify the request using exactly one label.
Sound system for a college festival -> recommendation
Projector versus LED screen -> comparison
Microphone making noise -> setup
Outdoor electrical cable safety -> safety
Thank you for the help -> other'''),
    ('human', '{question}')])
classifier = prompt | llm | StrOutputParser()

def classify(question):
    label = classifier.invoke({'question': question}).strip().lower()
    return label if label in ['recommendation','comparison','setup','safety','other'] else 'other'

extract_prompt = ChatPromptTemplate.from_messages([
    ('system', '''Return only a JSON object with keys intent, budget_inr,
equipment_type, event_date, venue_type, missing_information.
Use the classification labels recommendation, comparison, setup,
safety or other. Use null for unknown values
and a list of strings for missing_information. Do not guess.'''),
    ('human', '{question}')])
extract_chain = extract_prompt | llm | StrOutputParser()

def extract_enquiry(question):
    data = json.loads(extract_chain.invoke({'question': question}))
    keys = {'intent','budget_inr','equipment_type','event_date','venue_type','missing_information'}
    if not isinstance(data, dict) or set(data) != keys:
        raise ValueError('Unexpected JSON structure')
    return data

categories = {'projector':'Useful for displaying slides in a suitable indoor venue.',
              'speakers':'A sound system may require a mixer and power setup.',
              'lights':'Stage lighting needs mounting space and safe power access.'}

def estimate_total(price, quantity=1):
    """Calculate total cost using a user-supplied price."""
    if price < 0 or quantity < 0:
        raise ValueError('Values must be non-negative')
    return price * quantity

def log_call(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        print('Running:', fn.__name__)
        return fn(*args, **kwargs)
    return wrapper

@log_call
def category_note(equipment_type):
    return categories.get(equipment_type.strip().lower(), 'Category not found.')

@tool
def equipment_guide(equipment_type: str) -> str:
    """Explain a general event equipment category."""
    return category_note(equipment_type)

history = []
chat_prompt = ChatPromptTemplate.from_messages([
    ('system', SYSTEM), MessagesPlaceholder('history'), ('human', '{question}')])
chat = chat_prompt | llm | StrOutputParser()

def ask(question):
    if not question.strip():
        raise ValueError('Enter a question')
    answer = chat.invoke({'history': history, 'question': question})
    history.extend([HumanMessage(content=question), AIMessage(content=answer)])
    history[:] = history[-16:]
    return answer

def main():
    print(classify('What precautions are needed for cables on a stage?'))
    print(json.dumps(extract_enquiry('Need stage lights under 15000 rupees for an indoor college festival'), indent=2))
    print(estimate_total(1200, 4), estimate_total.__doc__)
    print(category_note('unknown'))
    print(equipment_guide.name, equipment_guide.description)
    print(equipment_guide.invoke({'equipment_type':'projector'}))
    while True:
        q = input('You: ').strip()
        if q.lower() in ('exit','quit','bye'): break
        if q.lower() == 'reset':
            history.clear()
            print('Memory cleared')
            continue
        try:
            print('EventNest AI:', ask(q))
        except Exception as e:
            print('Request failed:', type(e).__name__)

if __name__ == '__main__':
    main()
