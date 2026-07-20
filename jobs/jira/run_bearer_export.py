import os
import sys
from jira_exporter import JiraDataExporter

def main():
    # 1. Read configuration from environment
    BEARER_TOKEN = os.getenv("JIRA_BEARER_TOKEN")
    REFRESH_TOKEN = os.getenv("JIRA_REFRESH_TOKEN")
    CLIENT_ID = os.getenv("JIRA_CLIENT_ID")
    CLIENT_SECRET = os.getenv("JIRA_CLIENT_SECRET")
    CLOUD_ID = os.getenv("JIRA_CLOUD_ID")
    DOMAIN = os.getenv("JIRA_DOMAIN", "your-domain.atlassian.net")

    # Validate that we have either bearer token OR refresh credentials
    if not CLOUD_ID:
        print("ERROR: JIRA_CLOUD_ID environment variable is missing!")
        sys.exit(1)

    if not BEARER_TOKEN and not (REFRESH_TOKEN and CLIENT_ID and CLIENT_SECRET):
        print("=" * 60)
        print("ERROR: Insufficient OAuth credentials provided!")
        print("Provide either:")
        print("  Option A (Direct Bearer Token):")
        print("    export JIRA_BEARER_TOKEN='...'")
        print("    export JIRA_CLOUD_ID='...'")
        print("  Option B (Auto-Refreshing Token):")
        print("    export JIRA_REFRESH_TOKEN='...'")
        print("    export JIRA_CLIENT_ID='...'")
        print("    export JIRA_CLIENT_SECRET='...'")
        print("    export JIRA_CLOUD_ID='...'")
        print("=" * 60)
        sys.exit(1)

    print("Initializing Jira Data Extraction with OAuth Auto-Refresh capability...")

    # 2. Instantiate Exporter with Auto-Refresh credentials
    exporter = JiraDataExporter(
        domain=DOMAIN,
        bearer_token=BEARER_TOKEN,
        refresh_token=REFRESH_TOKEN,
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        cloud_id=CLOUD_ID,
        output_dir="./jira_data_export"
    )

    # 3. Run dataset extraction
    summary = exporter.run_full_export()

    print("\n" + "=" * 60)
    print("SUCCESS: Dataset saved to ./jira_data_export/")
    print(f"Total Projects: {summary.get('total_projects')}")
    print(f"Total Issues:   {summary.get('total_issues')}")
    print(f"Total Comments: {summary.get('total_comments')}")
    print(f"Unique Links:   {summary.get('unique_external_links')}")
    print("=" * 60)

if __name__ == "__main__":
    main()
