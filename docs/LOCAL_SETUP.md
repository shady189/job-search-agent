# Local Setup Guide
Follow these steps to get the Job Search AI Agent running on your local machine.

## Prerequisites
- **Python 3.10+** installed on your machine.
- An active **OpenAI API Key**.

## Step 1: Clone the Repository
Clone the project repository to your local machine and navigate into the directory:
```bash
git clone <your-repo-url>
cd jobSearchAgent
```

## Step 2: Set Up the Virtual Environment
It is highly recommended to use a virtual environment to manage dependencies.
```bash
# Create a virtual environment named 'venv'
python3 -m venv venv

# Activate the virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

## Step 3: Install Dependencies
With the virtual environment activated, install the required packages:
```bash
pip install -r requirements.txt
```

## Step 4: Configure Environment Variables
1. Create a file named `.env` in the root of the `jobSearchAgent` directory.
2. Add your OpenAI API key to the file:
```env
OPENAI_API_KEY=your_actual_api_key_here
```

## Step 5: Start the Server
You can start the server using the provided convenience script:
```bash
# Make the script executable (macOS/Linux only)
chmod +x start_server.sh

# Run the script
./start_server.sh
```

*(Alternatively, you can manually run the server by navigating to the `backend` folder and executing `python app.py`)*

## Step 6: Access the Application
Open your web browser and navigate to:
**http://127.0.0.1:5001**

You can now upload your PDF resume and test the application locally!
