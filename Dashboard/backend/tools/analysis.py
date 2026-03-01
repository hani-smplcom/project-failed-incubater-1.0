import pandas as pd
import logging
import os

logger = logging.getLogger("jarvis")

def analyze_dataset(file_path: str, query: str):
    """
    Analyzes a dataset (CSV/Excel) based on a natural language query (simulated or direct execution).
    For safety, this initial version specifically calculates basic stats or reads head.
    To be truly autonomous, we might let the LLM generate pandas code, but that's risky.
    We'll start with basic inspection.
    """
    logger.info(f"TOOL: Analyzing {file_path}")
    try:
        if not os.path.exists(file_path):
            return "Error: File does not exist."

        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        elif file_path.endswith('.xlsx'):
            df = pd.read_excel(file_path)
        else:
            return "Error: Unsupported file format."

        # Return a summary of the data to the LLM so it can answer the user's question.
        # The LLM asks "analyze this", we give it the schema and sample data.
        summary = f"Columns: {list(df.columns)}\n"
        summary += f"Shape: {df.shape}\n"
        summary += f"Head:\n{df.head().to_string()}\n"
        summary += f"Description:\n{df.describe().to_string()}"
        
        return summary
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        return f"Error analyzing data: {e}"
