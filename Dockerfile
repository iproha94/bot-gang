FROM python:3.12-slim

WORKDIR /app

RUN pip install --upgrade pip
RUN pip install --no-cache-dir poetry==2.2.1

# Configure poetry to not create virtual environment
RUN poetry config virtualenvs.create false

# Copy poetry files
COPY pyproject.toml poetry.lock* ./

# Install dependencies
RUN poetry install --only main --no-interaction --no-ansi

# Copy application code
COPY . .

# Run the bot
CMD ["python", "-m", "bot_gang"]
