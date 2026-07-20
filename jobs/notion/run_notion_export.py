import os
import sys
from notion_exporter import NotionDataExporter

def main():
    # Read configuration from environment variables
    NOTION_API_KEY = os.getenv("NOTION_API_KEY") or os.getenv("NOTION_TOKEN")
    OUTPUT_DIR = os.getenv("NOTION_OUTPUT_DIR", "./notion_data_export")

    if not NOTION_API_KEY:
        print("=" * 65)
        print("ERROR: NOTION_API_KEY environment variable is missing!")
        print("Please set your Notion Integration Token before running:")
        print("    export NOTION_API_KEY='secret_xyz...'")
        print("    python3 run_notion_export.py")
        print("=" * 65)
        sys.exit(1)

    print("Initializing Notion Data Exporter...")
    print(f"Target Output Directory: {os.path.abspath(OUTPUT_DIR)}")

    exporter = NotionDataExporter(
        api_key=NOTION_API_KEY,
        output_dir=OUTPUT_DIR
    )

    try:
        summary = exporter.run_full_export()

        print("\n" + "=" * 65)
        print(" SUCCESS: Notion Data Extraction Completed!")
        print(f" Output Location: {summary.get('output_directory')}")
        print(f" Total Databases: {summary.get('total_databases')}")
        print(f" Total Projects:  {summary.get('total_projects')}")
        print(f" Total Tasks:     {summary.get('total_tasks')}")
        print(f" Total Docs:      {summary.get('total_docs')}")
        print("=" * 65)
    except Exception as e:
        print(f"\n❌ Execution Failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
