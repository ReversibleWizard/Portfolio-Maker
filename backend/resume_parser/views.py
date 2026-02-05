import os
import re
import fitz  # PyMuPDF for PDFs
import docx
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from bson import ObjectId
from core import settings as core_settings

# Mongo collections
resume_collection = core_settings.mongo_db["resumes"]
portfolio_collection = core_settings.mongo_db["portfolio_data"]


class ResumeParserView(APIView):
    def post(self, request, *args, **kwargs):
        if 'file' not in request.FILES:
            return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

        uploaded_file = request.FILES['file']

        upload_dir = os.path.join(settings.BASE_DIR, "uploads")
        os.makedirs(upload_dir, exist_ok=True)

        file_path = os.path.join(upload_dir, uploaded_file.name)

        # Save file
        with open(file_path, "wb+") as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)

        # Extract text
        extracted_text = ""
        try:
            if uploaded_file.name.lower().endswith(".pdf"):
                doc = fitz.open(file_path)
                for page in doc:
                    extracted_text += page.get_text("text")
            elif uploaded_file.name.lower().endswith(".docx"):
                doc = docx.Document(file_path)
                for para in doc.paragraphs:
                    extracted_text += para.text + "\n"
            else:
                return Response({"error": "Unsupported file format"}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # Save resume text in Mongo
        resume_doc = {
            "user_id": str(request.user.id),
            "filename": uploaded_file.name,
            "parsed_text": extracted_text
        }
        result = resume_collection.insert_one(resume_doc)

        return Response({
            "message": "File uploaded and parsed successfully",
            "resume_id": str(result.inserted_id),
            "filename": uploaded_file.name
        }, status=status.HTTP_201_CREATED)


class ResumeRetrieveView(APIView):
    def get(self, request, resume_id, *args, **kwargs):
        try:
            resume_doc = resume_collection.find_one({"_id": ObjectId(resume_id)})
            if not resume_doc:
                return Response({"error": "Resume not found"}, status=status.HTTP_404_NOT_FOUND)

            return Response({
                "resume_id": str(resume_doc["_id"]),
                "filename": resume_doc.get("filename"),
                "parsed_text": resume_doc.get("parsed_text")
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ---------- Transformer Function ----------
def transform_resume_to_portfolio(resume_text):
    portfolio_data = {
        "name": None,
        "title": "Software Developer",  # default
        "summary": None,
        "skills": [],
        "education": [],
        "experience": [],
        "projects": []
    }

    lines = resume_text.splitlines()
    if lines:
        portfolio_data["name"] = lines[0].strip()

    # Skills
    skills_match = re.search(r"Skills[:\-](.*)", resume_text, re.IGNORECASE)
    if skills_match:
        skills_text = skills_match.group(1)
        portfolio_data["skills"] = [s.strip() for s in re.split(r"[,\|]", skills_text) if s.strip()]

    # Education
    edu_matches = re.findall(r"(B\.?Tech.*|Bachelor.*|Master.*|High School.*)", resume_text, re.IGNORECASE)
    for edu in edu_matches:
        portfolio_data["education"].append({"degree": edu.strip(), "institute": None, "year": None})

    # Experience
    exp_matches = re.findall(r"(Intern|Engineer|Developer|Manager).*", resume_text, re.IGNORECASE)
    for exp in exp_matches:
        portfolio_data["experience"].append({
            "role": exp.strip(),
            "company": None,
            "duration": None,
            "achievements": []
        })

    # Projects
    proj_matches = re.findall(r"(Project[:\-].*)", resume_text, re.IGNORECASE)
    for proj in proj_matches:
        portfolio_data["projects"].append({
            "name": proj.replace("Project:", "").strip(),
            "description": None,
            "tech": []
        })

    # Summary (2nd line as fallback)
    if len(lines) > 1:
        portfolio_data["summary"] = lines[1].strip()

    return portfolio_data


class GeneratePortfolioDataView(APIView):
    def post(self, request, resume_id, *args, **kwargs):
        try:
            resume_doc = resume_collection.find_one({"_id": ObjectId(resume_id)})
            if not resume_doc:
                return Response({"error": "Resume not found"}, status=status.HTTP_404_NOT_FOUND)

            resume_text = resume_doc.get("parsed_text", "")
            portfolio_json = transform_resume_to_portfolio(resume_text)

            portfolio_doc = {
                "resume_id": resume_id,
                "portfolio_json": portfolio_json
            }
            result = portfolio_collection.insert_one(portfolio_doc)

            return Response({
                "message": "Portfolio data generated",
                "portfolio_id": str(result.inserted_id)
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetPortfolioDataView(APIView):
    def get(self, request, resume_id, *args, **kwargs):
        try:
            portfolio_doc = portfolio_collection.find_one({"resume_id": resume_id})
            if not portfolio_doc:
                return Response({"error": "Portfolio data not found"}, status=status.HTTP_404_NOT_FOUND)

            return Response({
                "resume_id": resume_id,
                "portfolio_data": portfolio_doc["portfolio_json"]
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
