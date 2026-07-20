import os
import re
import json
import time
import logging
from typing import Dict, List, Any, Optional
import urllib.request
import urllib.parse
import urllib.error

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

NOTION_VERSION = "2022-06-28"
NOTION_API_BASE = "https://api.notion.com/v1"

class NotionDataExporter:
    """
    Comprehensive Notion Workspace Exporter.
    Extracts all accessible Users, Databases, Pages, Tasks, Projects, Docs,
    Block trees, Markdown documents, Comments, and Media links.
    Uses standard library urllib (zero external pip dependencies).
    """

    def __init__(self, api_key: str, output_dir: str = "./notion_data_export"):
        if not api_key:
            raise ValueError("Notion API Key (Integration Token) is required.")
        
        self.api_key = api_key
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "pages_md"), exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "pages_json"), exist_ok=True)

        self.media_links = []

    def _request(self, method: str, endpoint: str, payload: Optional[dict] = None, params: Optional[dict] = None) -> dict:
        """HTTP helper with exponential backoff for 429 rate limits and 5xx errors."""
        url = f"{NOTION_API_BASE}{endpoint}" if endpoint.startswith("/") else endpoint
        if params:
            url += "?" + urllib.parse.urlencode(params)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Notion-Version": NOTION_VERSION,
            "Content-Type": "application/json"
        }

        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        max_retries = 5
        backoff = 1.0

        for attempt in range(max_retries):
            req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
            try:
                with urllib.request.urlopen(req) as resp:
                    resp_data = resp.read().decode("utf-8")
                    return json.loads(resp_data) if resp_data else {}
            except urllib.error.HTTPError as e:
                status_code = e.code
                if status_code == 429:
                    retry_after = float(e.headers.get("Retry-After", backoff))
                    logging.warning(f"Rate limited (429). Retrying after {retry_after}s...")
                    time.sleep(retry_after)
                    backoff *= 2
                    continue
                
                err_body = e.read().decode("utf-8", errors="ignore")
                if attempt == max_retries - 1:
                    logging.error(f"HTTP request failed [{status_code}] for {url}: {err_body}")
                    raise RuntimeError(f"Notion API Error [{status_code}]: {err_body}") from e
                
                logging.warning(f"Attempt {attempt + 1} failed (HTTP {status_code}). Retrying in {backoff}s...")
                time.sleep(backoff)
                backoff *= 2

            except urllib.error.URLError as e:
                if attempt == max_retries - 1:
                    logging.error(f"Network error after {max_retries} attempts: {url} - {e}")
                    raise
                logging.warning(f"Attempt {attempt + 1} failed ({e}). Retrying in {backoff}s...")
                time.sleep(backoff)
                backoff *= 2

        return {}

    def extract_rich_text(self, rich_text_array: Optional[List[dict]]) -> str:
        """Extract plain text string from Notion rich text objects."""
        if not rich_text_array:
            return ""
        return "".join(item.get("plain_text", "") for item in rich_text_array if isinstance(item, dict))

    def parse_property_value(self, prop: dict) -> Any:
        """Parses Notion database property values into Python native data types."""
        if not isinstance(prop, dict):
            return str(prop)
            
        prop_type = prop.get("type")
        if not prop_type:
            return None

        val = prop.get(prop_type)
        if val is None:
            return None

        if prop_type in ["title", "rich_text"]:
            return self.extract_rich_text(val)
        elif prop_type in ["number", "checkbox", "url", "email", "phone_number"]:
            return val
        elif prop_type == "select":
            return val.get("name") if isinstance(val, dict) else None
        elif prop_type == "multi_select":
            return [item.get("name") for item in val if isinstance(item, dict)]
        elif prop_type == "status":
            return val.get("name") if isinstance(val, dict) else None
        elif prop_type == "date":
            return val.get("start") if isinstance(val, dict) else None
        elif prop_type == "people":
            return [p.get("name", p.get("id")) for p in val if isinstance(p, dict)]
        elif prop_type == "relation":
            return [r.get("id") for r in val if isinstance(r, dict)]
        elif prop_type == "formula":
            f_type = val.get("type")
            return val.get(f_type) if isinstance(val, dict) and f_type else None
        elif prop_type == "files":
            urls = []
            for f in val:
                if isinstance(f, dict):
                    f_type = f.get("type")
                    if f_type == "file":
                        url = f.get("file", {}).get("url")
                        urls.append(url)
                        if url: self.media_links.append({"name": f.get("name"), "url": url, "type": "file_property"})
                    elif f_type == "external":
                        url = f.get("external", {}).get("url")
                        urls.append(url)
                        if url: self.media_links.append({"name": f.get("name"), "url": url, "type": "external_property"})
            return urls
        elif prop_type in ["created_time", "last_edited_time"]:
            return val
        elif prop_type in ["created_by", "last_edited_by"]:
            return val.get("name", val.get("id")) if isinstance(val, dict) else None

        return str(val)

    def fetch_users(self) -> List[dict]:
        """Fetches all users/members in the Notion workspace."""
        logging.info("Fetching workspace users...")
        users = []
        has_more = True
        next_cursor = None

        while has_more:
            params = {"page_size": 100}
            if next_cursor:
                params["start_cursor"] = next_cursor

            try:
                res = self._request("GET", "/users", params=params)
                users.extend(res.get("results", []))
                has_more = res.get("has_more", False)
                next_cursor = res.get("next_cursor")
            except Exception as e:
                logging.warning(f"Could not fetch users list: {e}")
                break

        logging.info(f"Retrieved {len(users)} users.")
        return users

    def fetch_all_objects(self, object_filter: Optional[str] = None) -> List[dict]:
        """Fetches all accessible pages and databases via /v1/search endpoint with pagination."""
        logging.info(f"Searching workspace for accessible objects (filter={object_filter or 'ALL'})...")
        results = []
        has_more = True
        next_cursor = None

        while has_more:
            payload: Dict[str, Any] = {"page_size": 100}
            if object_filter:
                payload["filter"] = {"value": object_filter, "property": "object"}
            if next_cursor:
                payload["start_cursor"] = next_cursor

            res = self._request("POST", "/search", payload=payload)
            items = res.get("results", [])
            results.extend(items)

            has_more = res.get("has_more", False)
            next_cursor = res.get("next_cursor")

        logging.info(f"Discovered {len(results)} total workspace objects.")
        return results

    def fetch_database_rows(self, database_id: str) -> List[dict]:
        """Queries all entries inside a specific database with pagination."""
        results = []
        has_more = True
        next_cursor = None

        while has_more:
            payload: Dict[str, Any] = {"page_size": 100}
            if next_cursor:
                payload["start_cursor"] = next_cursor

            res = self._request("POST", f"/databases/{database_id}/query", payload=payload)
            items = res.get("results", [])
            results.extend(items)

            has_more = res.get("has_more", False)
            next_cursor = res.get("next_cursor")

        return results

    def fetch_comments(self, block_id: str) -> List[dict]:
        """Fetches comments attached to a specific page or block."""
        comments = []
        has_more = True
        next_cursor = None

        while has_more:
            params = {"block_id": block_id, "page_size": 100}
            if next_cursor:
                params["start_cursor"] = next_cursor

            try:
                res = self._request("GET", "/comments", params=params)
                comments.extend(res.get("results", []))
                has_more = res.get("has_more", False)
                next_cursor = res.get("next_cursor")
            except Exception:
                break

        return comments

    def fetch_block_children(self, block_id: str) -> List[dict]:
        """Recursively retrieves all child blocks for a page or block tree."""
        blocks = []
        has_more = True
        next_cursor = None

        while has_more:
            params: Dict[str, Any] = {"page_size": 100}
            if next_cursor:
                params["start_cursor"] = next_cursor

            res = self._request("GET", f"/blocks/{block_id}/children", params=params)
            items = res.get("results", [])

            for block in items:
                blocks.append(block)
                # Check for child block nesting
                if block.get("has_children") and block.get("type") not in ["child_page", "child_database"]:
                    child_id = block.get("id")
                    block["children"] = self.fetch_block_children(child_id)

            has_more = res.get("has_more", False)
            next_cursor = res.get("next_cursor")

        return blocks

    def render_blocks_to_markdown(self, blocks: List[dict], depth: int = 0) -> str:
        """Converts block elements into clean GitHub Flavored Markdown format."""
        md_lines = []
        indent = "  " * depth

        for block in blocks:
            b_type = block.get("type")
            if not b_type:
                continue

            content_obj = block.get(b_type, {})
            text = self.extract_rich_text(content_obj.get("rich_text")) if isinstance(content_obj, dict) else ""

            if b_type == "paragraph":
                md_lines.append(f"{indent}{text}\n")
            elif b_type == "heading_1":
                md_lines.append(f"{indent}# {text}\n")
            elif b_type == "heading_2":
                md_lines.append(f"{indent}## {text}\n")
            elif b_type == "heading_3":
                md_lines.append(f"{indent}### {text}\n")
            elif b_type == "bulleted_list_item":
                md_lines.append(f"{indent}- {text}")
            elif b_type == "numbered_list_item":
                md_lines.append(f"{indent}1. {text}")
            elif b_type == "to_do":
                checked = content_obj.get("checked", False)
                symbol = "[x]" if checked else "[ ]"
                md_lines.append(f"{indent}- {symbol} {text}")
            elif b_type == "toggle":
                md_lines.append(f"{indent}<details><summary>{text}</summary>\n")
            elif b_type == "code":
                lang = content_obj.get("language", "")
                md_lines.append(f"{indent}```{lang}\n{indent}{text}\n{indent}```\n")
            elif b_type == "quote":
                md_lines.append(f"{indent}> {text}\n")
            elif b_type == "callout":
                icon = content_obj.get("icon", {}).get("emoji", "💡") if isinstance(content_obj, dict) else "💡"
                md_lines.append(f"{indent}> {icon} {text}\n")
            elif b_type == "divider":
                md_lines.append(f"{indent}---\n")
            elif b_type == "child_page":
                title = content_obj.get("title", "Untitled Subpage")
                md_lines.append(f"{indent}📄 **Subpage:** {title}\n")
            elif b_type == "child_database":
                title = content_obj.get("title", "Untitled Database")
                md_lines.append(f"{indent}📊 **Database:** {title}\n")
            elif b_type in ["image", "video", "file", "pdf", "audio"]:
                file_url = ""
                if isinstance(content_obj, dict):
                    f_type = content_obj.get("type")
                    if f_type == "file": file_url = content_obj.get("file", {}).get("url", "")
                    elif f_type == "external": file_url = content_obj.get("external", {}).get("url", "")
                caption = self.extract_rich_text(content_obj.get("caption")) if isinstance(content_obj, dict) else ""
                caption_str = f" ({caption})" if caption else ""
                md_lines.append(f"{indent}![{b_type.upper()}{caption_str}]({file_url})\n")
                if file_url:
                    self.media_links.append({"type": b_type, "url": file_url, "caption": caption})
            elif b_type in ["bookmark", "embed", "link_preview"]:
                url = content_obj.get("url", "") if isinstance(content_obj, dict) else ""
                md_lines.append(f"{indent}[🔗 {b_type.replace('_', ' ').title()}]({url})\n")
            elif b_type == "table":
                # Tables handle nested table_rows in children
                md_lines.append(f"{indent}<!-- Table -->")

            elif b_type == "table_row":
                cells = content_obj.get("cells", []) if isinstance(content_obj, dict) else []
                cell_texts = [self.extract_rich_text(cell) for cell in cells]
                md_lines.append(f"{indent}| " + " | ".join(cell_texts) + " |")

            # Recursive children rendering
            if "children" in block and block["children"]:
                child_md = self.render_blocks_to_markdown(block["children"], depth + 1)
                md_lines.append(child_md)
                if b_type == "toggle":
                    md_lines.append(f"{indent}</details>\n")

        return "\n".join(md_lines)

    def extract_page_title(self, page_or_db: dict) -> str:
        """Extracts title string from page or database object."""
        obj_type = page_or_db.get("object")
        
        if obj_type == "database":
            title_arr = page_or_db.get("title", [])
            return self.extract_rich_text(title_arr) or "Untitled Database"
            
        elif obj_type == "page":
            props = page_or_db.get("properties", {})
            for p_name, p_val in props.items():
                if isinstance(p_val, dict) and p_val.get("type") == "title":
                    return self.extract_rich_text(p_val.get("title")) or "Untitled Page"
        
        return "Untitled Object"

    def run_full_export(self) -> dict:
        """Executes complete workspace extraction for Users, Databases, Pages, Tasks, Projects, Docs, and Media."""
        logging.info("==================================================")
        logging.info("Starting Notion COMPLETE Workspace Extraction...")
        logging.info("==================================================")

        # 0. Fetch Users
        users = self.fetch_users()
        self._save_json("users.json", users)

        # 1. Search all objects
        all_objects = self.fetch_all_objects()
        databases = [obj for obj in all_objects if obj.get("object") == "database"]
        pages = [obj for obj in all_objects if obj.get("object") == "page"]

        logging.info(f"Summary Discovered: {len(users)} Users, {len(databases)} Databases, {len(pages)} Pages.")

        exported_databases = []
        exported_projects = []
        exported_tasks = []
        exported_docs = []
        exported_comments = []

        # 2. Process Databases and Rows
        for db in databases:
            db_id = db.get("id")
            db_title = self.extract_page_title(db)
            logging.info(f"Processing Database: {db_title} ({db_id})...")

            rows = self.fetch_database_rows(db_id)
            parsed_rows = []

            for row in rows:
                row_id = row.get("id")
                props = row.get("properties", {})
                parsed_props = {}
                row_title = "Untitled Row"

                for prop_name, prop_data in props.items():
                    val = self.parse_property_value(prop_data)
                    parsed_props[prop_name] = val
                    if isinstance(prop_data, dict) and prop_data.get("type") == "title" and val:
                        row_title = str(val)

                item_data = {
                    "id": row_id,
                    "title": row_title,
                    "database_id": db_id,
                    "database_title": db_title,
                    "properties": parsed_props,
                    "url": row.get("url"),
                    "created_time": row.get("created_time"),
                    "last_edited_time": row.get("last_edited_time")
                }

                parsed_rows.append(item_data)

                # Classify items into Projects or Tasks
                title_db_lower = db_title.lower()
                if "project" in title_db_lower:
                    exported_projects.append(item_data)
                elif "task" in title_db_lower or "to do" in title_db_lower or "issue" in title_db_lower or "ticket" in title_db_lower:
                    exported_tasks.append(item_data)

            db_export = {
                "id": db_id,
                "title": db_title,
                "url": db.get("url"),
                "total_rows": len(parsed_rows),
                "properties_schema": list(db.get("properties", {}).keys()),
                "rows": parsed_rows
            }
            exported_databases.append(db_export)

        # 3. Process Pages & Block Content
        logging.info(f"Extracting full content for {len(pages)} pages...")
        for idx, page in enumerate(pages, 1):
            page_id = page.get("id")
            page_title = self.extract_page_title(page)
            parent_type = page.get("parent", {}).get("type", "workspace")

            logging.info(f"[{idx}/{len(pages)}] Extracting Page: '{page_title}' ({page_id})...")

            blocks = []
            markdown_content = ""
            try:
                blocks = self.fetch_block_children(page_id)
                markdown_content = f"# {page_title}\n\n" + self.render_blocks_to_markdown(blocks)
            except Exception as e:
                logging.warning(f"Could not fetch blocks for page {page_id}: {e}")

            # Fetch Comments for page
            comments = self.fetch_comments(page_id)
            if comments:
                exported_comments.append({
                    "page_id": page_id,
                    "page_title": page_title,
                    "comments": comments
                })

            props = page.get("properties", {})
            parsed_props = {k: self.parse_property_value(v) for k, v in props.items()}

            doc_entry = {
                "id": page_id,
                "title": page_title,
                "url": page.get("url"),
                "parent_type": parent_type,
                "parent": page.get("parent"),
                "properties": parsed_props,
                "created_time": page.get("created_time"),
                "last_edited_time": page.get("last_edited_time"),
                "blocks_count": len(blocks),
                "comments_count": len(comments)
            }

            exported_docs.append(doc_entry)

            # Save Markdown file
            safe_title = re.sub(r'[^\w\-_]', '_', page_title)[:50]
            file_name = f"{safe_title}_{page_id[:8]}.md"
            md_path = os.path.join(self.output_dir, "pages_md", file_name)
            with open(md_path, "w", encoding="utf-8") as f:
                f.write(markdown_content)

            # Save JSON block dump
            json_path = os.path.join(self.output_dir, "pages_json", f"{safe_title}_{page_id[:8]}.json")
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump({"meta": doc_entry, "blocks": blocks, "comments": comments}, f, indent=2, ensure_ascii=False)

        # 4. Save Workspace Master JSON Exports
        self._save_json("databases.json", exported_databases)
        self._save_json("projects.json", exported_projects)
        self._save_json("tasks.json", exported_tasks)
        self._save_json("docs.json", exported_docs)
        self._save_json("comments.json", exported_comments)
        self._save_json("media_links.json", self.media_links)

        summary = {
            "total_users": len(users),
            "total_databases": len(exported_databases),
            "total_projects": len(exported_projects),
            "total_tasks": len(exported_tasks),
            "total_docs": len(exported_docs),
            "total_comment_threads": len(exported_comments),
            "total_media_attachments": len(self.media_links),
            "output_directory": os.path.abspath(self.output_dir)
        }
        self._save_json("notion_export_summary.json", summary)

        logging.info("==================================================")
        logging.info("NOTION FULL EXTRACTION COMPLETE!")
        logging.info(f"Users:            {summary['total_users']}")
        logging.info(f"Databases:        {summary['total_databases']}")
        logging.info(f"Projects:          {summary['total_projects']}")
        logging.info(f"Tasks:             {summary['total_tasks']}")
        logging.info(f"Docs & Pages:      {summary['total_docs']}")
        logging.info(f"Comment Threads:   {summary['total_comment_threads']}")
        logging.info(f"Media & Files:     {summary['total_media_attachments']}")
        logging.info("==================================================")

        return summary

    def _save_json(self, filename: str, data: Any):
        file_path = os.path.join(self.output_dir, filename)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
