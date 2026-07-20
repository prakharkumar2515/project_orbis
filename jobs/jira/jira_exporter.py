import os
import re
import json
import time
import logging
from urllib.parse import urlparse
import requests
from requests.auth import HTTPBasicAuth

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

# Regex for URL extraction
URL_REGEX = r'https?://[^\s<>"\']+'

class JiraDataExporter:
    def __init__(self, domain: str, email: str = None, api_token: str = None, 
                 bearer_token: str = None, cloud_id: str = None,
                 refresh_token: str = None, client_id: str = None, client_secret: str = None,
                 output_dir: str = "./jira_data_export"):
        self.domain = domain.replace("https://", "").replace("http://", "").strip("/")
        self.refresh_token = refresh_token
        self.client_id = client_id
        self.client_secret = client_secret
        self.bearer_token = bearer_token
        
        # If Cloud ID is provided (standard for Atlassian OAuth 2.0 3LO / Forge API calls)
        if cloud_id:
            self.base_url = f"https://api.atlassian.com/ex/jira/{cloud_id}/rest/api/3"
            self.agile_url = f"https://api.atlassian.com/ex/jira/{cloud_id}/rest/agile/1.0"
        else:
            self.base_url = f"https://{self.domain}/rest/api/3"
            self.agile_url = f"https://{self.domain}/rest/agile/1.0"

        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.session = requests.Session()
        
        # If bearer token is missing but refresh details exist, perform initial refresh
        if not self.bearer_token and self.refresh_token and self.client_id and self.client_secret:
            logging.info("Bearer token missing. Generating initial token via Refresh Token...")
            self.refresh_access_token()

        # Configure Authentication: Bearer (Forge / OAuth) vs Basic (Email + Token)
        if self.bearer_token:
            self.session.headers.update({
                "Authorization": f"Bearer {self.bearer_token}",
                "Accept": "application/json",
                "Content-Type": "application/json"
            })
            logging.info("Authenticated using OAuth 2.0 / Forge Bearer Token.")
        elif email and api_token:
            self.session.auth = HTTPBasicAuth(email, api_token)
            self.session.headers.update({
                "Accept": "application/json",
                "Content-Type": "application/json"
            })
            logging.info(f"Authenticated using Basic Auth ({email}).")
        else:
            raise ValueError("Must provide (email + api_token), (bearer_token), OR (refresh_token + client_id + client_secret).")

    def refresh_access_token(self) -> bool:
        """Exchanges refresh_token for a brand new access_token automatically"""
        url = "https://auth.atlassian.com/oauth/token"
        payload = {
            "grant_type": "refresh_token",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "refresh_token": self.refresh_token
        }
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            self.bearer_token = data["access_token"]
            if "refresh_token" in data:
                self.refresh_token = data["refresh_token"]
                
            self.session.headers.update({"Authorization": f"Bearer {self.bearer_token}"})
            logging.info("Successfully refreshed OAuth 2.0 Bearer token!")
            return True
        except Exception as e:
            logging.error(f"Failed to refresh OAuth token: {e}")
            return False

    def _get(self, url: str, params: dict = None):
        """Helper GET request with automatic retry for rate limiting and token expiration"""
        retries = 3
        for attempt in range(retries):
            try:
                response = self.session.get(url, params=params)

                # Check for 401 Unauthorized (Expired Bearer Token)
                if response.status_code == 401 and self.refresh_token and self.client_id and self.client_secret:
                    logging.warning("Bearer token expired (401). Automatically refreshing token...")
                    if self.refresh_access_token():
                        # Retry GET with newly refreshed token
                        response = self.session.get(url, params=params)

                if response.status_code == 429: # Rate limited
                    retry_after = int(response.headers.get("Retry-After", 5))
                    logging.warning(f"Rate limited. Waiting {retry_after}s...")
                    time.sleep(retry_after)
                    continue

                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                if attempt == retries - 1:
                    logging.error(f"Failed to fetch {url}: {e}")
                    raise
                time.sleep(2 ** attempt)

    def parse_adf_to_markdown(self, adf_node) -> str:
        """Recursively parses Jira v3 ADF (Atlassian Document Format) into plain text/markdown"""
        if not adf_node:
            return ""
        if isinstance(adf_node, str):
            return adf_node
        if not isinstance(adf_node, dict):
            return ""

        node_type = adf_node.get("type", "")
        text = ""

        if node_type == "text":
            text_content = adf_node.get("text", "")
            # Apply marks (bold, code, links) if present
            marks = adf_node.get("marks", [])
            for mark in marks:
                m_type = mark.get("type")
                if m_type == "link":
                    href = mark.get("attrs", {}).get("href", "")
                    text_content = f"[{text_content}]({href})"
                elif m_type == "code":
                    text_content = f"`{text_content}`"
                elif m_type == "strong":
                    text_content = f"**{text_content}**"
            return text_content

        elif node_type == "inlineCard":
            url = adf_node.get("attrs", {}).get("url", "")
            return f" [{url}] " if url else ""

        elif node_type == "mediaSingle" or node_type == "media":
            return "[Media Attachment]"

        # Recurse through children content
        content_items = adf_node.get("content", [])
        child_texts = [self.parse_adf_to_markdown(child) for child in content_items]

        if node_type in ["paragraph", "heading"]:
            text = "".join(child_texts) + "\n\n"
        elif node_type == "bulletList":
            text = "\n".join([f"* {t.strip()}" for t in child_texts if t.strip()]) + "\n\n"
        elif node_type == "orderedList":
            text = "\n".join([f"1. {t.strip()}" for t in child_texts if t.strip()]) + "\n\n"
        elif node_type == "codeBlock":
            lang = adf_node.get("attrs", {}).get("language", "")
            text = f"```{lang}\n" + "".join(child_texts) + "\n```\n\n"
        elif node_type == "blockquote":
            text = "> " + "> ".join(child_texts) + "\n\n"
        else:
            text = "".join(child_texts)

        return text

    def extract_links_from_text(self, text: str) -> list:
        """Extracts and classifies external URLs from raw/parsed markdown text"""
        if not text:
            return []
        
        raw_urls = re.findall(URL_REGEX, text)
        links = []
        
        for url in set(raw_urls):
            clean_url = url.rstrip('.,;)!]')
            domain = urlparse(clean_url).netloc.lower()
            
            # Domain classification
            if "github.com" in domain or "gitlab.com" in domain:
                link_type = "GitHub_PR" if "/pull/" in clean_url or "/merge_requests/" in clean_url else "Code_Repo"
            elif "sentry.io" in domain or "datadoghq.com" in domain:
                link_type = "Monitoring_Trace"
            elif "figma.com" in domain or "miro.com" in domain:
                link_type = "Design_Spec"
            elif self.domain in domain and "/browse/" in clean_url:
                link_type = "Internal_Jira_Link"
            elif "confluence" in domain or "docs.google.com" in domain:
                link_type = "Documentation"
            else:
                link_type = "External_Web"

            links.append({
                "url": clean_url,
                "domain": domain,
                "link_type": link_type
            })
            
        return links

    def export_projects(self) -> list:
        """Fetch all Jira Projects"""
        logging.info("Pulling Projects...")
        url = f"{self.base_url}/project/search"
        projects = []
        start_at = 0
        
        while True:
            data = self._get(url, params={"startAt": start_at, "maxResults": 50})
            vals = data.get("values", [])
            projects.extend(vals)
            if data.get("isLast", True) or not vals:
                break
            start_at += len(vals)
            
        logging.info(f"Pulled {len(projects)} projects.")
        return projects

    def export_users(self) -> list:
        """Fetch users from Jira"""
        logging.info("Pulling Users...")
        url = f"{self.base_url}/users/search"
        try:
            users = self._get(url, params={"maxResults": 1000})
            logging.info(f"Pulled {len(users)} users.")
            return users
        except Exception as e:
            logging.warning(f"Could not fetch full user list (permission restricted): {e}")
            return []

    def export_comments_for_issue(self, issue_key: str) -> list:
        """Fetch all comments for a specific issue"""
        url = f"{self.base_url}/issue/{issue_key}/comment"
        comments = []
        start_at = 0
        
        while True:
            data = self._get(url, params={"startAt": start_at, "maxResults": 100})
            vals = data.get("comments", [])
            
            for c in vals:
                author = c.get("author", {})
                parsed_body = self.parse_adf_to_markdown(c.get("body", ""))
                comment_links = self.extract_links_from_text(parsed_body)
                
                comments.append({
                    "id": c.get("id"),
                    "author_account_id": author.get("accountId"),
                    "author_name": author.get("displayName", "Unknown"),
                    "created_at": c.get("created"),
                    "updated_at": c.get("updated"),
                    "body_markdown": parsed_body,
                    "extracted_links": comment_links
                })
                
            if start_at + len(vals) >= data.get("total", 0) or not vals:
                break
            start_at += len(vals)
            
        return comments

    def export_all_issues(self, jql: str = "ORDER BY created DESC") -> list:
        """Fetch all issues with complete fields, comments, and links"""
        logging.info(f"Pulling Issues with JQL: '{jql}'...")
        url = f"{self.base_url}/search"
        start_at = 0
        max_results = 100
        all_issues = []

        fields_to_request = [
            "summary", "description", "status", "priority", "issuetype",
            "project", "assignee", "reporter", "creator", "created", "updated",
            "components", "labels", "fixVersions", "issuelinks", "parent"
        ]

        while True:
            params = {
                "jql": jql,
                "startAt": start_at,
                "maxResults": max_results,
                "fields": ",".join(fields_to_request),
                "expand": "names"
            }
            data = self._get(url, params=params)
            raw_issues = data.get("issues", [])
            
            if not raw_issues:
                break

            for issue in raw_issues:
                key = issue["key"]
                fields = issue["fields"]
                
                # Parse Description ADF -> Markdown
                desc_markdown = self.parse_adf_to_markdown(fields.get("description"))
                desc_links = self.extract_links_from_text(desc_markdown)
                
                # Fetch Comments for this issue
                comments = self.export_comments_for_issue(key)
                
                # Process Issue Links
                issuelinks = []
                for link in fields.get("issuelinks", []):
                    link_type_name = link.get("type", {}).get("name")
                    outward_issue = link.get("outwardIssue", {}).get("key")
                    inward_issue = link.get("inwardIssue", {}).get("key")
                    
                    if outward_issue:
                        issuelinks.append({
                            "direction": "outward",
                            "relation": link.get("type", {}).get("outward", link_type_name),
                            "target_key": outward_issue
                        })
                    elif inward_issue:
                        issuelinks.append({
                            "direction": "inward",
                            "relation": link.get("type", {}).get("inward", link_type_name),
                            "target_key": inward_issue
                        })

                # Construct clean Issue record
                issue_record = {
                    "id": issue.get("id"),
                    "key": key,
                    "summary": fields.get("summary", ""),
                    "issue_type": fields.get("issuetype", {}).get("name"),
                    "status": fields.get("status", {}).get("name"),
                    "priority": fields.get("priority", {}).get("name") if fields.get("priority") else None,
                    "project": {
                        "id": fields.get("project", {}).get("id"),
                        "key": fields.get("project", {}).get("key"),
                        "name": fields.get("project", {}).get("name")
                    },
                    "parent_key": fields.get("parent", {}).get("key"),
                    "assignee": {
                        "account_id": fields.get("assignee", {}).get("accountId"),
                        "name": fields.get("assignee", {}).get("displayName")
                    } if fields.get("assignee") else None,
                    "reporter": {
                        "account_id": fields.get("reporter", {}).get("accountId"),
                        "name": fields.get("reporter", {}).get("displayName")
                    } if fields.get("reporter") else None,
                    "created_at": fields.get("created"),
                    "updated_at": fields.get("updated"),
                    "components": [c.get("name") for c in fields.get("components", [])],
                    "labels": fields.get("labels", []),
                    "description_markdown": desc_markdown,
                    "description_links": desc_links,
                    "comments": comments,
                    "issue_links": issuelinks
                }

                all_issues.append(issue_record)
                logging.info(f"Pulled issue [{key}] ({len(comments)} comments, {len(desc_links)} links in desc)")

            total = data.get("total", 0)
            start_at += len(raw_issues)
            logging.info(f"Progress: {start_at}/{total} issues pulled.")

            if start_at >= total:
                break

        return all_issues

    def run_full_export(self, jql: str = "ORDER BY created DESC"):
        """Run complete extraction pipeline and save output JSON files"""
        start_time = time.time()
        logging.info("=== STARTING FULL JIRA DATA EXTRACTION ===")

        projects = self.export_projects()
        users = self.export_users()
        issues = self.export_all_issues(jql=jql)

        # Collect global link catalog
        all_links = {}
        for issue in issues:
            for l in issue["description_links"]:
                all_links[l["url"]] = l
            for comment in issue["comments"]:
                for l in comment["extracted_links"]:
                    all_links[l["url"]] = l

        # Save to JSON files
        with open(os.path.join(self.output_dir, "projects.json"), "w", encoding="utf-8") as f:
            json.dump(projects, f, indent=2)

        with open(os.path.join(self.output_dir, "users.json"), "w", encoding="utf-8") as f:
            json.dump(users, f, indent=2)

        with open(os.path.join(self.output_dir, "issues.json"), "w", encoding="utf-8") as f:
            json.dump(issues, f, indent=2)

        with open(os.path.join(self.output_dir, "extracted_links.json"), "w", encoding="utf-8") as f:
            json.dump(list(all_links.values()), f, indent=2)

        summary = {
            "jira_domain": self.domain,
            "total_projects": len(projects),
            "total_users": len(users),
            "total_issues": len(issues),
            "total_comments": sum(len(i["comments"]) for i in issues),
            "unique_external_links": len(all_links),
            "execution_time_seconds": round(time.time() - start_time, 2)
        }

        with open(os.path.join(self.output_dir, "summary.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)

        logging.info("=== EXTRACTION COMPLETE ===")
        logging.info(json.dumps(summary, indent=2))
        return summary

if __name__ == "__main__":
    # Environment Variable Setup
    DOMAIN = os.getenv("JIRA_DOMAIN", "your-subdomain.atlassian.net")
    EMAIL = os.getenv("JIRA_EMAIL")
    TOKEN = os.getenv("JIRA_API_TOKEN")
    BEARER_TOKEN = os.getenv("JIRA_BEARER_TOKEN")
    CLOUD_ID = os.getenv("JIRA_CLOUD_ID")

    if BEARER_TOKEN:
        exporter = JiraDataExporter(domain=DOMAIN, bearer_token=BEARER_TOKEN, cloud_id=CLOUD_ID)
        exporter.run_full_export()
    elif EMAIL and TOKEN:
        exporter = JiraDataExporter(domain=DOMAIN, email=EMAIL, api_token=TOKEN)
        exporter.run_full_export()
    else:
        print("Error: Missing credentials!")
        print("Option 1 (Basic Auth): Set JIRA_DOMAIN, JIRA_EMAIL, and JIRA_API_TOKEN")
        print("Option 2 (Forge/OAuth): Set JIRA_DOMAIN and JIRA_BEARER_TOKEN (and optional JIRA_CLOUD_ID)")
