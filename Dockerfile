FROM python:3.12-slim

WORKDIR /app

COPY . /app

RUN python3 -m pip install --upgrade pip
RUN python3 -m pip install uv

# Create a virtual environment and activate it
RUN uv venv
ENV PATH="/app/.venv/bin:${PATH}"

# Clean and sync the virtual environment
RUN uv clean
RUN uv sync

# Expose ports for FastAPI and Streamlit
EXPOSE 8001
EXPOSE 8501

# Set the timezone to Helsinki/Europe
ENV TZ="Helsinki/Europe"

# Run the main application using Uvicorn
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]