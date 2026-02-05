# backend/agents/views.py
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import AgentTask
from .serializers import AgentTaskSerializer

# Import the refactored agent functions
from .social_media_agent import (
    SocialMediaAgent,
    extract_from_resume # <-- Import new function
)
from .profile_combine_agent import profile_data_combiner
from .designer_agent import generate_design_spec
from .resume_processing import process_resume_synchronously
from .coding_agent import generate_portfolio_code
from .code_review_agent import review_and_correct_code
from .chat_agent import handle_chat
from .orchestrator_agent import run_pipeline

# -----------------------------
# Resume Parser Agent View (New)
# -----------------------------
class ResumeParseView(APIView):
    """
    API to upload a resume (e.g., .txt, .md file), parse it, and store the structured data.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        user_id = str(request.user.id)
        
        if 'resume' not in request.FILES:
            return Response(
                {"error": "No resume file was uploaded. Please upload a file with the key 'resume'."},
                status=status.HTTP_400_BAD_REQUEST,
            )
            
        resume_file = request.FILES['resume']
        
        # Simple text extraction. For .pdf or .docx, you'd need libraries
        # like PyPDF2 or python-docx here.
        try:
            resume_text = resume_file.read().decode('utf-8')
        except Exception as e:
            return Response(
                {"error": f"Could not read the file. Please ensure it is a valid text file (e.g., .txt, .md). Error: {e}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            parsed_data = extract_from_resume(user_id, resume_text)
            return Response(
                {
                    "message": "Resume parsed and stored successfully.",
                    "result": parsed_data,
                },
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            return Response(
                {"error": f"An unexpected error occurred during parsing: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# -----------------------------
# Social Media Agent View
# -----------------------------
class SocialMediaFetchView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        user_id = str(request.user.id)

        linkedin_url = request.data.get("linkedin_url")
        github_username = request.data.get("github_username")
        leetcode_username = request.data.get("leetcode_username")

        if not any([linkedin_url, github_username, leetcode_username]):
            return Response(
                {"error": "Provide at least one of: linkedin_url, github_username, leetcode_username"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        agent = SocialMediaAgent()
        results = {}

        try:
            if linkedin_url:
                results["linkedin"] = agent.parse_linkedin(user_id, linkedin_url)

            if github_username:
                results["github"] = agent.parse_github(user_id, github_username)

            if leetcode_username:
                results["leetcode"] = agent.parse_leetcode(user_id, leetcode_username)

            return Response(
                {
                    "message": "Social media profiles fetched and saved successfully.",
                    "results": results,
                },
                status=status.HTTP_200_OK,
            )

        except Exception as e:
            return Response(
                {"error": f"Social media agent error: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

# ... (rest of the file remains the same)
# -----------------------------
# Profile Combiner Agent View
# -----------------------------
class ProfileCombineAgentView(APIView):
    # ... (no changes to this class, the logic is in the agent file)
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        try:
            user_id = str(request.user.id)
            combined_profile = profile_data_combiner(user_id)
            return Response(
                {"message": "Profile combined successfully", "combined_profile": combined_profile},
                status=status.HTTP_200_OK
            )
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": f"An unexpected error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# -----------------------------
# Designer Agent View
# -----------------------------
class DesignerAgentView(APIView):
    # ... (no changes to this class)
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        try:
            profile_data = request.data.get("profile_data")
            template = request.data.get("template", "modern")

            if not profile_data or not isinstance(profile_data, dict):
                return Response({"error": "A valid 'profile_data' JSON object is required."}, status=status.HTTP_400_BAD_REQUEST)

            design_spec = generate_design_spec(profile_data, template)
            
            return Response(
                {"message": "Design specification generated successfully", "design_spec": design_spec},
                status=status.HTTP_200_OK
            )
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": f"An unexpected error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# -----------------------------
# Generic Task Management Views
# -----------------------------
class AgentTaskCreateView(generics.GenericAPIView):
    # ... (no changes to this class)
    serializer_class = AgentTaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        task_id = AgentTask.create(
            user_id=str(request.user.id),
            agent_type=serializer.validated_data["agent_type"],
            input_data=serializer.validated_data["input_data"],
        )
        return Response({"task_id": task_id, "status": "pending"}, status=status.HTTP_202_ACCEPTED)

class AgentTaskDetailView(generics.RetrieveAPIView):
    # ... (no changes to this class)
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request, pk):
        task = AgentTask.find_by_id(pk)
        if not task:
            return Response({"error": "Task not found"}, status=status.HTTP_404_NOT_FOUND)
        
        if task.get("user_id") != str(request.user.id):
            return Response({"error": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)

        task["id"] = str(task["_id"])
        del task["_id"]
        
        serializer = AgentTaskSerializer(instance=task)
        return Response(serializer.data)


# ... (your other agent function imports like profile_data_combiner, etc.)


# -----------------------------
# NEW: Synchronous Resume Processing View
# -----------------------------
class ResumeProcessView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        if 'resume_file' not in request.FILES:
            return Response({"error": "No resume_file provided."}, status=status.HTTP_400_BAD_REQUEST)
        
        resume_file = request.FILES['resume_file']
        user_id = str(request.user.id)

        # Save the file to a temporary location to be processed
        upload_dir = os.path.join(settings.BASE_DIR, "uploads", "resumes")
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, resume_file.name)
        
        with open(file_path, "wb+") as destination:
            for chunk in resume_file.chunks():
                destination.write(chunk)
        
        try:
            # This is a direct, blocking call. The user's request will hang here.
            result = process_resume_synchronously(file_path, user_id)
            
            # Optionally, clean up the uploaded file after processing
            # os.remove(file_path)

            return Response(result, status=status.HTTP_200_OK)
            
        except (RuntimeError, ValueError) as e:
            # Catch errors from the processing pipeline
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        except Exception as e:
            # Catch any other unexpected errors
            return Response({"error": f"An unexpected error occurred: {e}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ---------------------------
# Coding Agent
# ---------------------------
class CodingAgentView(APIView):
    def post(self, request, *args, **kwargs):
        profile_data = request.data.get("profile_data")
        design_instructions = request.data.get("design_instructions")
        tech_stack = request.data.get("tech_stack", "html-css")

        if not profile_data or not design_instructions:
            return Response(
                {"error": "profile_data and design_instructions are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            code_files = generate_portfolio_code(profile_data, design_instructions, tech_stack)
            return Response({"status": "success", "code_files": code_files}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        

# -------------------------
# Code Review Agent
# -------------------------
class CorrectionAgentView(APIView):
    def post(self, request):
        """
        Accepts code files and runs them through the correction agent.
        Example body:
        {
            "code_files": {
                "index.html": "<html><h1>Hello</h1></html>",
                "style.css": "body { color: red; }"
            },
            "tech_stack": "html-css"
        }
        """
        code_files = request.data.get("code_files")
        tech_stack = request.data.get("tech_stack", "html-css")

        if not code_files:
            return Response({"error": "code_files is required"}, status=status.HTTP_400_BAD_REQUEST)

        result = review_and_correct_code(code_files, tech_stack)
        return Response(result, status=status.HTTP_200_OK)
    

# --------------------------
# Chat - Review Agent
# --------------------------
class ChatAgentView(APIView):
    def post(self, request, *args, **kwargs):
        user_id = request.data.get("user_id")
        message = request.data.get("message")

        if not user_id or not message:
            return Response({"error": "user_id and message are required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            reply = handle_chat(user_id, message)
            return Response({"reply": reply}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
# -------------------------
# Orchestration Agent
# -------------------------
class PipelineOrchestratorView(APIView):
    def post(self, request, *args, **kwargs):
        try:
            user_id = request.data.get("user_id")
            template_choice = request.data.get("template", "default")
            auth_header = request.headers.get("Authorization", "")


            if not user_id:
                return Response({"error": "user_id required"}, status=status.HTTP_400_BAD_REQUEST)

            result = run_pipeline(user_id, template_choice, auth_header)
            return Response(result, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)