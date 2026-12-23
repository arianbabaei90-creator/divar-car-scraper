FROM python:3.12slim
WORKDIR /divar
ENV PYTHONUNBUFFERED=1
COPY requirpments.txt .
RUN pip install --n-cache-dir -r requirpments.txt
COPY . .
CMD ["uvicorn","fapi:app","--host","0.0.0.0","--port","8000"]

