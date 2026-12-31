# The box that runs the pipeline and the dashboard
FROM python:3.13-slim

WORKDIR /app

# Install libraries first, so Docker can reuse this step when only the code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "pipeline.py"]
