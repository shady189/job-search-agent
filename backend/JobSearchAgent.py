import os
# pyrefly: ignore [missing-import]
import fitz  # PyMuPDF
from dotenv import load_dotenv
# pyrefly: ignore [missing-import]
from agno.agent import Agent
# pyrefly: ignore [missing-import]
from agno.models.openai import OpenAIChat
import requests
from bs4 import BeautifulSoup
import json

def read_pdf(file_path: str) -> str:
    """Reads a PDF file and extracts all text from it."""
    if not os.path.exists(file_path):
        return f"Error: The file {file_path} was not found."
    
    text = ""
    try:
        doc = fitz.open(file_path)
        for page in doc:
            text += page.get_text()
        return text
    except Exception as e:
        return f"Error reading PDF: {e}"

def web_search(query: str, max_results: int = 5) -> str:
    """Use this function to search the web for a query."""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    data = {"q": query}
    try:
        res = requests.post("https://html.duckduckgo.com/html/", data=data, headers=headers)
        soup = BeautifulSoup(res.text, "html.parser")
        results = []
        for a in soup.find_all("a", class_="result__url"):
            results.append({"url": a.get("href"), "title": a.text.strip()})
            if len(results) >= max_results:
                break
        return json.dumps(results)
    except Exception as e:
        return f"Error: {e}"

def read_prompt(file_path: str) -> str:
    """Reads the agent prompt from a text file."""
    if not os.path.exists(file_path):
        return "Error: Prompt file not found."
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

def main():
    # Load environment variables
    load_dotenv()
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        print("Please set your OPENAI_API_KEY in the .env file.")
        return

    # Configuration files
    base_dir = os.path.dirname(os.path.abspath(__file__))
    resume_path = os.path.join(base_dir, "input", "resume.pdf")
    prompt_path = os.path.join(base_dir, "prompts", "agent_prompt.txt")
    output_path = os.path.join(base_dir, "output", "job_search_results.txt")
    template_path = os.path.join(base_dir, "template.html")
    html_output_path = os.path.join(base_dir, "output", "job_search_results.html")

    # Step 1: Read the customizable prompt
    system_prompt = read_prompt(prompt_path)
    if "Error" in system_prompt:
        print(system_prompt)
        return
        
    print(f"Reading resume from: {resume_path} ...")
    resume_text = read_pdf(resume_path)
    
    if "Error:" in resume_text and not os.path.exists(resume_path):
        print(f"Warning: {resume_path} not found. Please place your resume in the directory and name it 'resume.pdf', or update the path in this script.")
        # We can still run the agent for demonstration without it if the user wants, but it's better to exit
        # For testing purposes we'll let it continue but warn the user.
        resume_text = "[No resume provided. Assume a software engineer profile for demonstration.]"

    # Step 2: Initialize the Agno Agent with OpenAI and DuckDuckGo
    print("Initializing Job Search Agent...")
    agent = Agent(
        model=OpenAIChat(id="gpt-4o"), # Or gpt-3.5-turbo
        description="You are a career counselor and job search expert.",
        instructions=system_prompt,
        tools=[web_search],
    )

    # Step 3: Run the agent
    print("Agent is performing research. This may take a minute...")
    user_message = f"Here is my resume text:\n\n{resume_text}\n\nPlease search for relevant jobs and provide the strategy as instructed."
    
    response = agent.run(user_message)
    
    # Extract the string content
    # Agno run() returns an object. The text is usually in response.content
    final_output = response.content
    
    # Step 4: Write the output to a text file
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(final_output)
        
    print(f"\nSuccess! The job search results have been saved to '{output_path}'.")

    # Step 5: Generate HTML output based on the template
    html_prompt_path = os.path.join(base_dir, "prompts", "htmlPrompt.txt")
    if os.path.exists(template_path) and os.path.exists(html_prompt_path):
        print(f"Generating HTML report from template...")
        with open(template_path, "r", encoding="utf-8") as f:
            template_content = f.read()
        
        raw_html_prompt = read_prompt(html_prompt_path)
        html_prompt = raw_html_prompt.replace("[FINAL_OUTPUT]", final_output).replace("[TEMPLATE_CONTENT]", template_content)
        
        html_agent = Agent(model=OpenAIChat(id="gpt-4o"))
        print("Formatting results into HTML. This may take a minute...")
        html_response = html_agent.run(html_prompt)
        
        html_final = html_response.content
        if html_final.startswith("```html"):
            html_final = html_final[7:]
        if html_final.endswith("```"):
            html_final = html_final[:-3]
            
        with open(html_output_path, "w", encoding="utf-8") as f:
            f.write(html_final.strip())
        print(f"Success! The HTML job search results have been saved to '{html_output_path}'.")
    else:
        print(f"Warning: {template_path} or {html_prompt_path} not found. Skipping HTML generation.")

if __name__ == "__main__":
    main()
