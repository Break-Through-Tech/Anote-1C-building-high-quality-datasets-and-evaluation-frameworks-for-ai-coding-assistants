FROM python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7
RUN pip install --no-cache-dir numpy==2.5.3 pandas==3.0.5 openpyxl==3.1.5 python-docx==1.2.0 pypdf==7.2.0 pytest==8.4.1 pytest-json-ctrf==0.3.5
ARG MAIN_FORMATS=0
RUN if [ "$MAIN_FORMATS" = "1" ]; then pip install --no-cache-dir python-pptx==1.0.2 reportlab==4.4.3 matplotlib==3.10.8 scipy==1.16.3; fi
WORKDIR /work
USER 65534:65534
