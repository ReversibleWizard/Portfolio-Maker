# backend/agents/social_media_agent.py
import os
import requests
import json
import logging
import time
from typing import Optional
from urllib.parse import urlparse
from dotenv import load_dotenv
import google.generativeai as genai
from core import settings as core_settings

load_dotenv()
logger = logging.getLogger(__name__)

# Configure Gemini (for resume parsing only)
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
MODEL_NAME = "gemini-2.5-pro"
model = genai.GenerativeModel(MODEL_NAME)

# Mongo collections (LinkedIn removed)
github_collection = core_settings.mongo_db["github_profiles"]
leetcode_collection = core_settings.mongo_db["leetcode_profiles"]
resume_collection = core_settings.mongo_db["resume_profiles"]

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}

REQUEST_TIMEOUT = 12
RETRY_ATTEMPTS = 3
RETRY_BACKOFF = 1.2


# ------------------------- UTILS ------------------------------

def _safe_request(url: str):
    for attempt in range(1, RETRY_ATTEMPTS + 1):
        try:
            r = requests.get(url, headers=DEFAULT_HEADERS, timeout=REQUEST_TIMEOUT)
            r.raise_for_status()
            return r
        except Exception as e:
            logger.warning(f"[Attempt {attempt}] GET {url} failed: {e}")
            if attempt < RETRY_ATTEMPTS:
                time.sleep(RETRY_BACKOFF ** attempt)
    return None


def _extract_username(url_or_username: str) -> str:
    parsed = urlparse(url_or_username)
    if parsed.netloc:  
        path = parsed.path.strip("/").split("/")
        return path[-1] if path else url_or_username
    return url_or_username


# ------------------------ SOCIAL MEDIA AGENT -------------------------

class SocialMediaAgent:
    def __init__(self):
        self.github_collection = github_collection
        self.leetcode_collection = leetcode_collection
        self.resume_collection = resume_collection

    # ------------------- GITHUB -----------------------

    def _fetch_repo_languages(self, username: str, repo: str):
        url = f"https://api.github.com/repos/{username}/{repo}/languages"
        r = _safe_request(url)
        return r.json() if r else {}

    def parse_github(self, user_id: str, github_url_or_username: str) -> dict:
        username = _extract_username(github_url_or_username)

        # --- Basic profile ---
        basic_r = _safe_request(f"https://api.github.com/users/{username}")
        if basic_r:
            basic = basic_r.json()
        else:
            basic = {"login": username, "error": "GitHub user not found or rate-limited"}
            repos = []
        
        # --- Fetch all public repos ---
        repos_r = _safe_request(
            f"https://api.github.com/users/{username}/repos?per_page=200&sort=updated"
        )
        repos = repos_r.json() if repos_r else []

        # --- Build complete repo list ---
        full_repo_data = []
        for repo in repos:
            repo_name = repo.get("name")
            lang_data = self._fetch_repo_languages(username, repo_name)

            full_repo_data.append({
                "name": repo_name,
                "full_name": repo.get("full_name"),
                "description": repo.get("description"),
                "topics": repo.get("topics", []),
                "languages": lang_data,
                "stars": repo.get("stargazers_count"),
                "forks": repo.get("forks_count"),
                "watchers": repo.get("watchers_count"),
                "open_issues": repo.get("open_issues_count"),
                "visibility": repo.get("visibility"),
                "homepage": repo.get("homepage"),
                "default_branch": repo.get("default_branch"),
                "created_at": repo.get("created_at"),
                "updated_at": repo.get("updated_at"),
                "pushed_at": repo.get("pushed_at"),
                "size_kb": repo.get("size"),
                "url": repo.get("html_url"),
            })

        # --- Top languages summary ---
        lang_count = {}
        for repo in full_repo_data:
            for lang in repo["languages"]:
                lang_count[lang] = lang_count.get(lang, 0) + 1

        sorted_languages = sorted(lang_count.items(), key=lambda x: x[1], reverse=True)
        top_languages = [x[0] for x in sorted_languages]

        data = {
            "username": username,
            "name": basic.get("name") or username,
            "bio": basic.get("bio"),
            "profile_url": f"https://github.com/{username}",
            "avatar": basic.get("avatar_url"),
            "total_public_repos": len(full_repo_data),
            "top_languages": top_languages,
            "repos": full_repo_data
        }

        # Save to DB
        self.github_collection.update_one(
            {"user_id": str(user_id)}, {"$set": {"data": data}}, upsert=True
        )

        return data

    # ------------------- LEETCODE -----------------------

    def parse_leetcode(self, user_id: str, leetcode_url_or_username: str) -> dict:
        user = _extract_username(leetcode_url_or_username)
        graphql_url = "https://leetcode.com/graphql/"
        query = """
query getUserProfile($username: String!) {
  matchedUser(username: $username) {
    username
    profile {
      realName
      aboutMe
      ranking
      userAvatar
    }
    submitStats {
      acSubmissionNum {
        difficulty
        count
      }
    }
    contest {
      rating
      topPercentage
    }
  }
}
"""
        variables = {"username": user}
        payload = {"query": query, "variables": variables}

        try:
            r = requests.post(graphql_url, json=payload, timeout=REQUEST_TIMEOUT)
            data = r.json()
        except:
            data = {"error": "leetcode_fetch_failed"}

        self.leetcode_collection.update_one(
            {"user_id": str(user_id)}, {"$set": {"data": data}}, upsert=True
        )
        return data

    # ------------------- RESUME (always called) -----------------------

    def extract_from_resume(self, user_id: str, resume_text: str) -> dict:
        prompt = f"""
Parse the resume below into structured JSON:
{{name, email, phone, linkedin, summary, experiences, education, skills, projects}}

Resume:
{resume_text}
"""

        try:
            resp = model.generate_content(prompt)
            txt = resp.text.strip()
            parsed = json.loads(txt)
        except:
            parsed = {"error": "resume_parse_failed"}

        self.resume_collection.update_one(
            {"user_id": str(user_id)}, {"$set": {"data": parsed}}, upsert=True
        )
        return parsed


# ---------------- WRAPPERS ------------------

_agent = SocialMediaAgent()

def extract_from_github(user_id: str, github_url: str):
    """
    Skip GitHub call if URL empty.
    """
    if not github_url or not str(github_url).strip():
        return None
    return _agent.parse_github(user_id, github_url)


def extract_from_leetcode(user_id: str, leetcode_url: str):
    """
    Skip LeetCode call if URL empty.
    """
    if not leetcode_url or not str(leetcode_url).strip():
        return None
    return _agent.parse_leetcode(user_id, leetcode_url)


def extract_from_resume(user_id: str, resume_text: str):
    """
    Resume is ALWAYS parsed.
    """
    return _agent.extract_from_resume(user_id, resume_text)
