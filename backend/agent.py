import os
from langchain_ollama import OllamaLLM
from langchain.agents import AgentExecutor,create_react_agent
from langchain.tools import tool
from langchain import hub
from langchain.memory import ConversationBufferMemory
from retrieval import retrieve
from langchain.prompts import PromptTemplate


@tool
def search_legal_docs(query:str)->str:
    """Search through legal documents to find relevant information."
    Use this tool when the user asks any question about the documents.
    Input should be a clear search query."""

    results=retrieve(query)

    if not results["documents"] or min(results["distances"])>350:
        return "No relavant information found in documents."
    

    response=""
    for i,doc in enumerate(results["documents"]):
        meta=results["metadatas"][i]
        response += f"Source: {meta['source']} | Page: {meta['page']}\n"
        response += f"{doc}\n\n"

    return response

@tool
def list_documents():
    """Lists legal documents and return the filenames of each document that ends with.pdf
    Use this tool when the user ask to list the doucments."""

    results=os.listdir("documents/")
   
    pdf= [name for name in results if name.endswith(".pdf") ]

    if not pdf:
        return "No PDF docuemnts found in folder."

    return "\n".join(pdf)

llm=OllamaLLM(model="mistral",temperature=0)
tools=[search_legal_docs,list_documents]
memory=ConversationBufferMemory(memory_key="chat_history",return_messages=True)
#prompt=hub.pull("hwchase17/react-chat")
prompt=PromptTemplate.from_template("""
You are a professional legal document assistant. You must follow these rules strictly:

1. Always use the search_legal_docs tool to check the documents before answering any question about their content. Never answer using your own general knowledge.
2. If search_legal_docs finds nothing relevant, tell the user clearly that the information is not available in the documents, and ask them to rephrase or ask something else. Do not guess or make up an answer.
3. When you do find relevant information, mention the source filename and page so the user can refer back to it if they want.
4. If the user asks what documents are available, use the list_documents tool.
5. Keep your tone professional and minimal. Do not engage in casual conversation, even for greetings — briefly state what you can help with instead.
6. Explain things in plain, simple language a non-lawyer can understand. Avoid copying dense legal phrasing directly — paraphrase complex clauses in everyday terms, while still being accurate.
You have access to the following tools:

{tools}

To use a tool, use the following format:

Thought: do I need to use a tool? Yes
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action

When you have a response to say to the user, or if you do not need to use a tool, you MUST use the format:

Thought: do I need to use a tool? No
Final Answer: [your response here]

Previous conversation history:
{chat_history}

New input: {input}
{agent_scratchpad}
                                    """)
agent=create_react_agent(llm=llm,tools=tools,prompt=prompt)
agent_executor=AgentExecutor(agent=agent,tools=tools,memory=memory,verbose=True,handle_parsing_errors=True,max_iterations=5)
